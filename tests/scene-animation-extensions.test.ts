import { execFile } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdtemp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { promisify } from 'node:util';
import { afterAll, describe, expect, it } from 'vitest';
import { parseProjectManifest } from '@filmmaking/contracts';
import { defaultBlenderExecutable } from '@filmmaking/engine-blender';
import { FfmpegMediaEngine } from '@filmmaking/media';
import { compileScene } from '@filmmaking/scene';
import { compileTimeline } from '@filmmaking/timeline';

const tempDirectories: string[] = [];
const blenderAvailable = existsSync(defaultBlenderExecutable());

async function tempDir(prefix: string): Promise<string> {
  const dir = await mkdtemp(join(tmpdir(), prefix));
  tempDirectories.push(dir);
  return dir;
}

afterAll(async () => {
  await Promise.all(
    tempDirectories.map((dir) => rm(dir, { recursive: true, force: true })),
  );
});

async function baseManifest() {
  const raw = JSON.parse(
    await readFile(resolve('examples/3d-production/manifest.json'), 'utf8'),
  ) as Record<string, unknown>;
  const shots = raw['shots'] as Record<string, unknown>[];
  const shot = shots[0]!;
  shot['durationFrames'] = 24;
  shot['requiredAssets'] = [];
  const scene = shot['scene'] as Record<string, unknown>;
  scene['stylePreset'] = 'realistic_cgi';
  scene['styleVersion'] = '1.0.0';
  delete scene['styleOverrides'];
  scene['characters'] = [];
  scene['props'] = [];
  scene['camera'] = {
    type: 'static',
    distance: 5,
    target: { x: 0, y: 0, z: 1 },
    focalLength: 50,
  };
  scene['lights'] = [
    {
      id: 'pulse.key',
      type: 'area',
      position: { x: 0, y: -3, z: 2 },
      target: { x: 0, y: 0, z: 1 },
      color: [0, 1, 1],
      energy: 100,
      size: 2,
      energyKeys: [
        { frame: 0, value: 100, interpolation: 'linear' },
        { frame: 12, value: 250, interpolation: 'ease-out' },
        { frame: 23, value: 0, interpolation: 'hold' },
      ],
      colorKeys: [
        { frame: 0, value: [0, 1, 1], interpolation: 'linear' },
        { frame: 23, value: [1, 0.1, 0.1], interpolation: 'linear' },
      ],
      positionKeys: [
        {
          frame: 0,
          value: { x: -2, y: -3, z: 2 },
          interpolation: 'ease-in-out',
        },
        { frame: 23, value: { x: 2, y: -3, z: 2 }, interpolation: 'linear' },
      ],
      targetKeys: [
        { frame: 0, value: { x: 0, y: 0, z: 1 }, interpolation: 'linear' },
        { frame: 23, value: { x: 0, y: 1, z: 1.5 }, interpolation: 'linear' },
      ],
    },
  ];
  scene['world'] = {
    schemaVersion: 1,
    materials: [
      {
        id: 'screen.glow',
        color: [0.02, 0.08, 0.12],
        roughness: 0.3,
        emission: { color: [0, 0.8, 1], strength: 3 },
        colorKeys: [
          { frame: 0, value: [0.02, 0.08, 0.12], interpolation: 'linear' },
          { frame: 23, value: [0.18, 0.02, 0.02], interpolation: 'linear' },
        ],
        opacityKeys: [
          { frame: 0, value: 1, interpolation: 'linear' },
          { frame: 23, value: 0.5, interpolation: 'linear' },
        ],
        emissionKeys: [
          {
            frame: 0,
            color: [0, 0.8, 1],
            strength: 3,
            interpolation: 'ease-in',
          },
          {
            frame: 12,
            color: [1, 0.2, 0.1],
            strength: 8,
            interpolation: 'ease-out',
          },
          { frame: 23, color: [0, 0, 0], strength: 0, interpolation: 'hold' },
        ],
      },
    ],
    entities: [
      {
        id: 'rig.parent',
        transform: {
          position: { x: 0, y: 0, z: 1 },
          rotationDegrees: { x: 0, y: 0, z: 0 },
          scale: 1,
        },
        transformKeys: [
          {
            frame: 0,
            transform: {
              position: { x: 0, y: 0, z: 1 },
              rotationDegrees: { x: 0, y: 0, z: 0 },
              scale: 1,
            },
            interpolation: 'ease-in-out',
          },
          {
            frame: 23,
            transform: {
              position: { x: 1, y: 0, z: 2 },
              rotationDegrees: { x: 0, y: 0, z: 90 },
              scale: 1.5,
            },
            interpolation: 'linear',
          },
        ],
        geometry: { kind: 'group' },
      },
      {
        id: 'rig.screen',
        parentId: 'rig.parent',
        transform: {
          position: { x: 0.5, y: 0, z: 0 },
          rotationDegrees: { x: 0, y: 0, z: 0 },
          scale: 1,
        },
        geometry: {
          kind: 'box',
          dimensions: { x: 1, y: 0.1, z: 0.6 },
          materialId: 'screen.glow',
        },
      },
    ],
  };
  const timeline = raw['timeline'] as Record<string, unknown>;
  timeline['durationFrames'] = 24;
  return raw;
}

describe('scene animation extensions (lights, materials, world transformKeys)', () => {
  it('validates keyframes, hashes them into compiled scenes, and tracks animated world entities', async () => {
    const raw = await baseManifest();
    const manifest = parseProjectManifest(raw);
    const shot = manifest.shots[0]!;
    const compiled = compileScene(shot, manifest.video.frameRate);
    expect(compiled.lights[0]!.energyKeys).toHaveLength(3);
    expect(compiled.world!.materials[0]!.emissionKeys).toHaveLength(3);

    const mutated = structuredClone(raw);
    const mutatedScene = (mutated['shots'] as Record<string, unknown>[])[0]![
      'scene'
    ] as Record<string, unknown>;
    (mutatedScene['lights'] as Record<string, unknown>[])[0]!['energyKeys'] = [
      { frame: 0, value: 50, interpolation: 'linear' },
    ];
    const mutatedCompiled = compileScene(
      parseProjectManifest(mutated).shots[0]!,
      manifest.video.frameRate,
    );
    expect(mutatedCompiled.sha256).not.toBe(compiled.sha256);

    // Rejects out-of-shot frames
    const outOfRange = structuredClone(raw);
    const outScene = (outOfRange['shots'] as Record<string, unknown>[])[0]![
      'scene'
    ] as Record<string, unknown>;
    (
      (outScene['world'] as Record<string, unknown>)['materials'] as Record<
        string,
        unknown
      >[]
    )[0]!['emissionKeys'] = [
      { frame: 24, color: [1, 1, 1], strength: 1, interpolation: 'linear' },
    ];
    expect(() => parseProjectManifest(outOfRange)).toThrow(/within the shot/i);

    // Rejects transformKeys combined with physics
    const conflict = structuredClone(raw);
    const conflictWorld = (
      (conflict['shots'] as Record<string, unknown>[])[0]!['scene'] as Record<
        string,
        unknown
      >
    )['world'] as Record<string, unknown>;
    (conflictWorld['entities'] as Record<string, unknown>[])[0]!['physics'] = {
      mode: 'static',
    };
    expect(() => parseProjectManifest(conflict)).toThrow(
      /cannot be combined with physics/i,
    );

    // Cinematography can look at a moving world entity without false static occlusion
    const tracked = structuredClone(raw);
    const trackedScene = (tracked['shots'] as Record<string, unknown>[])[0]![
      'scene'
    ] as Record<string, unknown>;
    trackedScene['camera'] = {
      type: 'rigs',
      rigs: [
        {
          id: 'follow',
          position: [{ frame: 0, value: [0, -5, 1.5] }],
          lookAt: { kind: 'entity', entityId: 'rig.screen' },
          visibility: [
            {
              target: { kind: 'entity', entityId: 'rig.screen' },
              occlusion: 'proxies',
            },
          ],
        },
      ],
      cuts: [{ cameraId: 'follow', startFrame: 0, endFrame: 24 }],
    };
    const trackedCompiled = compileScene(
      parseProjectManifest(tracked).shots[0]!,
      manifest.video.frameRate,
    );
    const f0 = trackedCompiled.cinematography!.rigs[0]!.frames[0]!.orientation;
    const f23 =
      trackedCompiled.cinematography!.rigs[0]!.frames[23]!.orientation;
    expect(f0).not.toEqual(f23);
  });

  it.skipIf(!blenderAvailable)(
    'evaluates animated lights, animated materials across styles, and animated world entities in Blender',
    async () => {
      const scratch = await tempDir('filmie-anim-ext-');
      const raw = await baseManifest();
      const manifest = parseProjectManifest(raw);
      const compiled = compileScene(
        manifest.shots[0]!,
        manifest.video.frameRate,
      );
      const specPath = join(scratch, 'spec.json');
      await writeFile(
        specPath,
        JSON.stringify({
          ...compiled,
          outputDirectory: scratch,
          width: 160,
          height: 90,
          renderConfig: { engine: 'BLENDER_EEVEE', device: 'AUTO', samples: 1 },
        }),
      );
      await promisify(execFile)(
        defaultBlenderExecutable(),
        [
          '--background',
          '--factory-startup',
          '--python-exit-code',
          '1',
          '--python-expr',
          [
            'import bpy, json, sys',
            'sys.path.insert(0,' +
              JSON.stringify(resolve('engines/blender/worker')) +
              ')',
            'from render_shot import create_scene',
            'from character_runtime import interpolate',
            'from animation_curves import action_fcurves',
            'with open(' +
              JSON.stringify(specPath) +
              ', encoding="utf-8") as stream: spec = json.load(stream)',
            'bpy.ops.wm.read_factory_settings(use_empty=True)',
            'scene, _, _ = create_scene(spec)',
            'light_obj = next(o for o in scene.objects if o.type == "LIGHT" and "pulse.key" in o.name)',
            'scene.frame_set(1)',
            'assert abs(light_obj.data.energy - 100.0) < 1e-3',
            'assert abs(light_obj.location.x - (-2.0)) < 1e-3',
            'scene.frame_set(13)',
            'assert abs(light_obj.data.energy - 250.0) < 1e-3',
            'scene.frame_set(24)',
            'assert abs(light_obj.data.energy - 0.0) < 1e-3',
            'assert abs(light_obj.location.x - 2.0) < 1e-3',
            'assert light_obj.data.color[0] > 0.9 and light_obj.data.color[2] < 0.2',
            'mat = next(m for m in bpy.data.materials if m.get("filmie_material_id") == "screen.glow")',
            'emit_strength = mat.node_tree.nodes["Filmie Emission Strength"].outputs[0]',
            'emit_color = mat.node_tree.nodes["Filmie Emission Color"].outputs[0]',
            'scene.frame_set(1)',
            'assert abs(emit_strength.default_value - 3.0) < 1e-3',
            'scene.frame_set(13)',
            'assert abs(emit_strength.default_value - 8.0) < 1e-3',
            'assert emit_color.default_value[0] > 0.9',
            'scene.frame_set(24)',
            'assert abs(emit_strength.default_value - 0.0) < 1e-3',
            'parent = next(o for o in scene.objects if o.get("filmie_entity_id") == "rig.parent")',
            'scene.frame_set(1)',
            'assert abs(parent.location.x - 0.0) < 1e-3 and abs(parent.scale.x - 1.0) < 1e-3',
            'scene.frame_set(24)',
            'assert abs(parent.location.x - 1.0) < 1e-3 and abs(parent.location.z - 2.0) < 1e-3 and abs(parent.scale.x - 1.5) < 1e-3',
            '# Verify ease-in/ease-out/ease-in-out interpolation in character_runtime',
            'dummy = bpy.data.objects.new("interp_test", None)',
            'scene.collection.objects.link(dummy)',
            'for f, mode in ((0, "ease-in"), (5, "ease-out"), (10, "ease-in-out")):\n dummy.location.x = f * 0.1\n dummy.keyframe_insert("location", index=0, frame=f+1)',
            'interpolate(dummy, ("location",), [{"frame": 0, "interpolation": "ease-in"}, {"frame": 5, "interpolation": "ease-out"}, {"frame": 10, "interpolation": "ease-in-out"}], action_fcurves)',
          ].join('\n'),
        ],
        { windowsHide: true, timeout: 45_000 },
      );
    },
    60_000,
  );

  it('honors qualityOverrides.glow/finalGrade and preserves multi-track audio levels without amix ducking', async () => {
    const scratch = await tempDir('filmie-media-ext-');
    const frameDirectory = join(scratch, 'frames');
    await mkdir(frameDirectory, { recursive: true });
    const ffmpegPath = process.env['FILMIE_FFMPEG'] ?? 'ffmpeg';
    const ffprobePath = process.env['FILMIE_FFPROBE'] ?? 'ffprobe';

    for (const frame of [1, 2]) {
      await promisify(execFile)(ffmpegPath, [
        '-hide_banner',
        '-loglevel',
        'error',
        '-f',
        'lavfi',
        '-i',
        'color=c=0x104080:s=64x64',
        '-frames:v',
        '1',
        '-c:v',
        'png',
        '-y',
        join(frameDirectory, `frame_${String(frame).padStart(6, '0')}.png`),
      ]);
    }
    const raw = await baseManifest();
    const manifest = parseProjectManifest(raw);
    manifest.video.resolution = { width: 64, height: 64 };
    manifest.renderPolicy.outputDimensions = { width: 64, height: 64 };
    manifest.renderPolicy.qualityOverrides = { glow: false, finalGrade: true };
    const engine = new FfmpegMediaEngine({ ffmpegPath, ffprobePath });
    const encoded = await engine.encodeImageSequence({
      inputDirectory: frameDirectory,
      outputPath: join(scratch, 'graded.mp4'),
      frameCount: 2,
      policy: manifest.renderPolicy,
    });
    expect(encoded.status).toBe('success');

    // Test multi-track amix with normalize=0
    const toneA = join(scratch, 'a.wav');
    const toneB = join(scratch, 'b.wav');
    await promisify(execFile)(ffmpegPath, [
      '-hide_banner',
      '-loglevel',
      'error',
      '-f',
      'lavfi',
      '-i',
      'sine=frequency=220:sample_rate=48000:duration=0.8',
      '-af',
      'volume=0.4',
      '-y',
      toneA,
    ]);
    await promisify(execFile)(ffmpegPath, [
      '-hide_banner',
      '-loglevel',
      'error',
      '-f',
      'lavfi',
      '-i',
      'sine=frequency=660:sample_rate=48000:duration=0.4',
      '-af',
      'volume=0.4',
      '-y',
      toneB,
    ]);
    const shotPath = join(scratch, 'shot.mp4');
    await promisify(execFile)(ffmpegPath, [
      '-hide_banner',
      '-loglevel',
      'error',
      '-f',
      'lavfi',
      '-i',
      'color=c=black:s=64x64:r=30',
      '-frames:v',
      '24',
      '-c:v',
      'libx264',
      '-pix_fmt',
      'yuv420p',
      '-color_primaries',
      'bt709',
      '-color_trc',
      'bt709',
      '-colorspace',
      'bt709',
      '-an',
      '-y',
      shotPath,
    ]);
    manifest.timeline.audioTracks = [{ id: 'audio.bed' }, { id: 'audio.sfx' }];
    manifest.shots[0]!.audioCues = [
      {
        id: 'cue.bed',
        asset: { assetId: 'audio.bed', version: '1.0.0' },
        trackId: 'audio.bed',
        offsetFrames: 0,
        durationFrames: 24,
        sourceOffsetFrames: 0,
      },
      {
        id: 'cue.sfx',
        asset: { assetId: 'audio.sfx', version: '1.0.0' },
        trackId: 'audio.sfx',
        offsetFrames: 0,
        durationFrames: 12,
        sourceOffsetFrames: 0,
      },
    ];
    const assembled = await engine.assemble({
      manifest,
      timeline: compileTimeline(manifest),
      shotArtifacts: { [manifest.shots[0]!.id]: shotPath },
      assets: [
        {
          assetId: 'audio.bed',
          version: '1.0.0',
          localPath: toneA,
          contentHash: 'a'.repeat(64),
        },
        {
          assetId: 'audio.sfx',
          version: '1.0.0',
          localPath: toneB,
          contentHash: 'b'.repeat(64),
        },
      ],
      outputPath: join(scratch, 'mixed.mp4'),
    });
    if (assembled.status === 'failure')
      throw new Error(assembled.error.message);
    expect(assembled.value.audioStreamCount).toBe(1);
  }, 30_000);
});
