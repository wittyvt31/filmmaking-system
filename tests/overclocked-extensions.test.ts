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

describe('pipeline extensions for text meshes, fresnel beams, prop overrides, and fades', () => {
  it('validates text meshes, fresnelFade materials, prop materialOverrides, and clip fades', async () => {
    const raw = JSON.parse(
      await readFile(resolve('examples/3d-production/manifest.json'), 'utf8'),
    ) as Record<string, unknown>;
    const shots = raw['shots'] as Record<string, unknown>[];
    const shot = shots[0]!;
    shot['durationFrames'] = 30;
    shot['requiredAssets'] = [
      { assetId: 'prop.cyber-console', version: '1.0.0' },
    ];
    const scene = shot['scene'] as Record<string, unknown>;
    scene['stylePreset'] = 'realistic_cgi';
    scene['styleVersion'] = '1.0.0';
    delete scene['styleOverrides'];
    scene['characters'] = [];
    scene['camera'] = {
      type: 'static',
      distance: 5,
      target: { x: 0, y: 0, z: 1 },
      focalLength: 50,
    };
    scene['props'] = [
      {
        id: 'console.override',
        asset: { assetId: 'prop.cyber-console', version: '1.0.0' },
        transform: {
          position: { x: 0, y: 0, z: 0 },
          rotationDegrees: { x: 0, y: 0, z: 0 },
          scale: 1,
        },
        materialOverrides: { mode: 'all', materialId: 'mat.beam' },
      },
    ];
    scene['world'] = {
      schemaVersion: 1,
      materials: [
        {
          id: 'mat.beam',
          color: [0, 0, 0],
          roughness: 1,
          emission: { color: [0.05, 0.85, 1], strength: 4 },
          fresnelFade: { power: 2.2, blend: 0.5 },
        },
        {
          id: 'mat.hud_text',
          color: [1, 1, 1],
          roughness: 0.4,
          emission: { color: [1, 1, 1], strength: 3 },
        },
      ],
      meshes: [
        {
          id: 'mesh.title',
          materialId: 'mat.hud_text',
          shape: {
            kind: 'text',
            body: 'PROMETHEUS',
            size: 0.3,
            alignX: 'center',
            alignY: 'center',
          },
        },
      ],
      entities: [
        {
          id: 'hud.title',
          transform: {
            position: { x: 0, y: 0, z: 1 },
            rotationDegrees: { x: 90, y: 0, z: 0 },
            scale: 1,
          },
          geometry: { kind: 'mesh', meshId: 'mesh.title' },
        },
      ],
    };
    const timeline = raw['timeline'] as {
      durationFrames: number;
      videoTracks: { id: string; clips: Record<string, unknown>[] }[];
      audioTracks: unknown[];
      transitions: unknown[];
    };
    timeline.durationFrames = 30;
    timeline.videoTracks[0]!.clips[0]!['fadeInFrames'] = 6;
    timeline.videoTracks[0]!.clips[0]!['fadeOutFrames'] = 6;

    const manifest = parseProjectManifest(raw);
    const compiledTimeline = compileTimeline(manifest);
    expect(compiledTimeline.videoTracks[0]!.clips[0]!.fadeInFrames).toBe(6);
    expect(compiledTimeline.videoTracks[0]!.clips[0]!.fadeOutFrames).toBe(6);

    const compiled = compileScene(manifest.shots[0]!, manifest.video.frameRate);
    expect(compiled.props[0]?.materialOverrides).toEqual({
      mode: 'all',
      materialId: 'mat.beam',
    });
  });

  it.skipIf(!blenderAvailable)(
    'builds text meshes, fresnelFade shader nodes, and prop materialOverrides in Blender',
    async () => {
      const scratch = await tempDir('filmie-overclocked-ext-');
      const registry = JSON.parse(
        await readFile(resolve('examples/world-blackout/assets.json'), 'utf8'),
      ) as {
        assetId: string;
        version: string;
        sourceUri: string;
        contentHash: string;
        metadata: Record<string, unknown>;
        descriptor?: unknown;
      }[];
      const consoleAsset = registry.find(
        (entry) => entry.assetId === 'prop.cyber-console',
      )!;
      const raw = JSON.parse(
        await readFile(resolve('examples/3d-production/manifest.json'), 'utf8'),
      ) as Record<string, unknown>;
      const shots = raw['shots'] as Record<string, unknown>[];
      const shot = shots[0]!;
      shot['durationFrames'] = 12;
      shot['requiredAssets'] = [
        { assetId: 'prop.cyber-console', version: '1.0.0' },
      ];
      const scene = shot['scene'] as Record<string, unknown>;
      scene['stylePreset'] = 'realistic_cgi';
      scene['styleVersion'] = '1.0.0';
      delete scene['styleOverrides'];
      scene['characters'] = [];
      scene['props'] = [
        {
          id: 'console.override',
          asset: { assetId: 'prop.cyber-console', version: '1.0.0' },
          transform: {
            position: { x: 0, y: 0, z: 0 },
            rotationDegrees: { x: 0, y: 0, z: 0 },
            scale: 1,
          },
          materialOverrides: { mode: 'all', materialId: 'mat.beam' },
        },
      ];
      scene['camera'] = {
        type: 'static',
        distance: 5,
        target: { x: 0, y: 0, z: 1 },
        focalLength: 50,
      };
      scene['world'] = {
        schemaVersion: 1,
        materials: [
          {
            id: 'mat.beam',
            color: [0, 0, 0],
            roughness: 1,
            emission: { color: [0.05, 0.85, 1], strength: 4 },
            fresnelFade: { power: 2.2, blend: 0.5 },
          },
          {
            id: 'mat.hud_text',
            color: [1, 1, 1],
            roughness: 0.4,
            emission: { color: [1, 1, 1], strength: 3 },
          },
        ],
        meshes: [
          {
            id: 'mesh.title',
            materialId: 'mat.hud_text',
            shape: {
              kind: 'text',
              body: 'PROMETHEUS',
              size: 0.3,
              alignX: 'center',
              alignY: 'center',
            },
          },
        ],
        entities: [
          {
            id: 'hud.title',
            transform: {
              position: { x: 0, y: 0, z: 1 },
              rotationDegrees: { x: 90, y: 0, z: 0 },
              scale: 1,
            },
            geometry: { kind: 'mesh', meshId: 'mesh.title' },
          },
        ],
      };
      const timeline = raw['timeline'] as { durationFrames: number };
      timeline.durationFrames = 12;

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
          props: compiled.props.map((prop) => ({
            ...prop,
            asset: {
              assetId: consoleAsset.assetId,
              version: consoleAsset.version,
              format: 'glb',
              localPath: resolve(
                'examples/world-blackout',
                consoleAsset.sourceUri,
              ),
              contentHash: consoleAsset.contentHash,
              metadata: consoleAsset.metadata,
              ...(consoleAsset.descriptor
                ? { descriptor: consoleAsset.descriptor }
                : {}),
            },
          })),
          outputDirectory: scratch,
          width: 160,
          height: 284,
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
            'with open(' +
              JSON.stringify(specPath) +
              ', encoding="utf-8") as stream: spec = json.load(stream)',
            'bpy.ops.wm.read_factory_settings(use_empty=True)',
            'scene, entity_roots, control_objects = create_scene(spec)',
            'title = next(o for o in scene.objects if o.type == "MESH" and "mesh.title" in o.data.name)',
            'assert len(title.data.vertices) > 50 and len(title.data.polygons) > 20',
            'beam = next(m for m in bpy.data.materials if m.get("filmie_material_id") == "mat.beam")',
            'assert any(n.bl_idname == "ShaderNodeLayerWeight" for n in beam.node_tree.nodes)',
            'console = entity_roots["console.override"]',
            'meshes = [o for o in console.children_recursive if o.type == "MESH"]',
            'assert meshes and all(s.material == beam for o in meshes for s in o.material_slots)',
            'assert "__articulation_nodes" in control_objects["console.override"]',
          ].join('\n'),
        ],
        { windowsHide: true, timeout: 45_000 },
      );
    },
    60_000,
  );

  it('assembles video clips with fadeInFrames, fadeOutFrames, and 2-frame black gap', async () => {
    const scratch = await tempDir('filmie-fade-gap-');
    await mkdir(scratch, { recursive: true });
    const ffmpegPath = process.env['FILMIE_FFMPEG'] ?? 'ffmpeg';
    const ffprobePath = process.env['FILMIE_FFPROBE'] ?? 'ffprobe';
    const clipA = join(scratch, 'a.mp4');
    const clipB = join(scratch, 'b.mp4');
    for (const [path, color] of [
      [clipA, '0x00ffff'],
      [clipB, '0xffffff'],
    ] as const) {
      await promisify(execFile)(ffmpegPath, [
        '-hide_banner',
        '-loglevel',
        'error',
        '-f',
        'lavfi',
        '-i',
        `color=c=${color}:s=90x160:r=30`,
        '-frames:v',
        '15',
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
        path,
      ]);
    }
    const raw = JSON.parse(
      await readFile(resolve('examples/3d-production/manifest.json'), 'utf8'),
    ) as Record<string, unknown>;
    raw['video'] = {
      resolution: { width: 90, height: 160 },
      frameRate: { numerator: 30, denominator: 1 },
    };
    (raw['renderPolicy'] as Record<string, unknown>)['outputDimensions'] = {
      width: 90,
      height: 160,
    };
    const shotA = (raw['shots'] as Record<string, unknown>[])[0]!;
    shotA['id'] = 'shot.a';
    shotA['durationFrames'] = 15;
    shotA['requiredAssets'] = [];
    delete shotA['audioCues'];
    delete shotA['scene'];
    const shotB = structuredClone(shotA);
    shotB['id'] = 'shot.b';
    raw['shots'] = [shotA, shotB];
    raw['timeline'] = {
      durationFrames: 32,
      videoTracks: [
        {
          id: 'video.main',
          clips: [
            { shotId: 'shot.a', startFrame: 0, fadeInFrames: 5 },
            { shotId: 'shot.b', startFrame: 17, fadeOutFrames: 5 },
          ],
        },
      ],
      audioTracks: [],
      transitions: [],
    };
    const manifest = parseProjectManifest(raw);
    const engine = new FfmpegMediaEngine({ ffmpegPath, ffprobePath });
    const result = await engine.assemble({
      manifest,
      timeline: compileTimeline(manifest),
      shotArtifacts: { 'shot.a': clipA, 'shot.b': clipB },
      assets: [],
      outputPath: join(scratch, 'master.mp4'),
    });
    if (result.status === 'failure') throw new Error(result.error.message);
    expect(result.value.frameCount).toBe(32);
    expect(result.value.width).toBe(90);
    expect(result.value.height).toBe(160);
  }, 30_000);
});
