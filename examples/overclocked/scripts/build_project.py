"""Assemble assets.json (reused + newly built) and manifest.json for OVERCLOCKED (9:16, 18s)."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORLD_BLACKOUT_ASSETS = ROOT.parent / "world-blackout" / "assets.json"
FACIAL_ASSETS = ROOT.parent / "facial-performance" / "assets.json"
ASSETS_JSON = ROOT / "assets.json"
MANIFEST_JSON = ROOT / "manifest.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def build_assets_registry() -> None:
    existing = json.loads(ASSETS_JSON.read_text(encoding="utf-8"))
    # Keep only the freshly built overclocked procedural props
    overclocked_props = [
        e for e in existing
        if e["assetId"] in ("prop.finger-key", "prop.concentric-eye", "prop.macro-eye")
    ]

    # Reuse performer.glb from examples/facial-performance
    facial_list = json.loads(FACIAL_ASSETS.read_text(encoding="utf-8"))
    performer = dict(next(e for e in facial_list if e["assetId"] == "character.facial-performer"))
    performer["sourceUri"] = "../facial-performance/performer.glb"

    # Reuse prop.cyber-console and prop.power-reactor from examples/world-blackout
    wb_list = json.loads(WORLD_BLACKOUT_ASSETS.read_text(encoding="utf-8"))
    cyber_console = dict(next(e for e in wb_list if e["assetId"] == "prop.cyber-console"))
    cyber_console["sourceUri"] = "../world-blackout/" + cyber_console["sourceUri"]
    if "metadata" in cyber_console and "diagnosticReport" in cyber_console["metadata"]:
        md = dict(cyber_console["metadata"])
        md.pop("diagnosticReport", None)
        cyber_console["metadata"] = md

    power_reactor = dict(next(e for e in wb_list if e["assetId"] == "prop.power-reactor"))
    power_reactor["sourceUri"] = "../world-blackout/" + power_reactor["sourceUri"]
    if "metadata" in power_reactor and "diagnosticReport" in power_reactor["metadata"]:
        md = dict(power_reactor["metadata"])
        md.pop("diagnosticReport", None)
        power_reactor["metadata"] = md

    # Register synthesized WAV audio assets
    audio_entries = []
    for asset_id, filename in [
        ("audio.overclocked-bed", "overclocked-bed.wav"),
        ("audio.overclocked-sfx", "overclocked-sfx.wav"),
        ("audio.vo-julian-1", "vo-julian-1.wav"),
        ("audio.vo-ai", "vo-ai.wav"),
        ("audio.vo-julian-2", "vo-julian-2.wav"),
    ]:
        p = ROOT / "assets" / "audio" / filename
        audio_entries.append({
            "assetId": asset_id,
            "version": "1.0.0",
            "type": "audio",
            "sourceUri": f"assets/audio/{filename}",
            "contentHash": sha256_file(p),
            "metadata": {"sampleRate": 48000, "channels": 2},
            "license": {"name": "Filmie Overclocked audio", "restrictions": []},
            "provenance": {"source": "Synthesized for OVERCLOCKED teaser trailer"},
        })

    registry = overclocked_props + [performer, cyber_console, power_reactor] + audio_entries
    ASSETS_JSON.write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")


def shot_01_the_siphon() -> dict:
    """[0:00 - 0:06] (180 frames) Silhouette Julian before vertical cyan slit, nodes aligning into rotating core, city lights flickering out."""
    core_pos = (0.0, 0.4, 4.65)
    materials = [
        {"id": "mat.void_floor", "color": [0.004, 0.006, 0.010], "metallic": 0.45, "roughness": 0.22},
        {"id": "mat.julian_silhouette", "color": [0.005, 0.006, 0.009], "metallic": 0.15, "roughness": 0.36},
        {"id": "mat.console_dim", "color": [0.008, 0.04, 0.06], "metallic": 0.2, "roughness": 0.25,
         "emission": {"color": [0.02, 0.52, 0.72], "strength": 1.1}},
        {"id": "mat.slit_core", "color": [0.15, 0.88, 1.0], "metallic": 0.0, "roughness": 0.1,
         "emission": {"color": [0.10, 0.88, 1.0], "strength": 4.2},
         "emissionKeys": [
             {"frame": 0, "color": [0.06, 0.82, 1.0], "strength": 3.4, "interpolation": "ease-in-out"},
             {"frame": 90, "color": [0.12, 0.90, 1.0], "strength": 4.6, "interpolation": "ease-in-out"},
             {"frame": 179, "color": [0.18, 0.95, 1.0], "strength": 5.2, "interpolation": "linear"},
         ]},
        {"id": "mat.slit_volume", "color": [0.0, 0.0, 0.0], "metallic": 0.0, "roughness": 1.0,
         "opacity": 0.72,
         "emission": {"color": [0.02, 0.78, 1.0], "strength": 2.4},
         "fresnelFade": {"power": 2.6, "blend": 0.5}},
        {"id": "mat.node_cyan", "color": [0.02, 0.22, 0.38], "metallic": 0.4, "roughness": 0.2,
         "emission": {"color": [0.04, 0.68, 1.0], "strength": 2.8},
         "emissionKeys": [
             {"frame": 0, "color": [0.02, 0.40, 0.85], "strength": 1.4, "interpolation": "ease-in"},
             {"frame": 48, "color": [0.05, 0.74, 1.0], "strength": 3.0, "interpolation": "ease-out"},
             {"frame": 179, "color": [0.10, 0.86, 1.0], "strength": 3.8, "interpolation": "linear"},
         ]},
        {"id": "mat.vector_beam", "color": [0.01, 0.14, 0.32], "metallic": 0.0, "roughness": 0.2,
         "opacity": 0.0,
         "opacityKeys": [
             {"frame": 0, "value": 0.0, "interpolation": "hold"},
             {"frame": 42, "value": 0.0, "interpolation": "linear"},
             {"frame": 56, "value": 0.82, "interpolation": "ease-out"},
             {"frame": 179, "value": 0.92, "interpolation": "linear"},
         ],
         "emission": {"color": [0.03, 0.52, 1.0], "strength": 2.4},
         "emissionKeys": [
             {"frame": 0, "color": [0.02, 0.42, 0.95], "strength": 0.0, "interpolation": "hold"},
             {"frame": 42, "color": [0.02, 0.42, 0.95], "strength": 0.0, "interpolation": "linear"},
             {"frame": 58, "color": [0.03, 0.58, 1.0], "strength": 2.2, "interpolation": "ease-in-out"},
             {"frame": 120, "color": [0.06, 0.72, 1.0], "strength": 2.9, "interpolation": "ease-in-out"},
             {"frame": 179, "color": [0.12, 0.82, 1.0], "strength": 3.5, "interpolation": "linear"},
         ]},
        {"id": "mat.core_frame", "color": [0.01, 0.06, 0.11], "metallic": 0.85, "roughness": 0.24,
         "emission": {"color": [0.01, 0.38, 0.62], "strength": 0.42}},
        {"id": "mat.core_glow", "color": [0.03, 0.32, 0.52], "metallic": 0.1, "roughness": 0.15,
         "emission": {"color": [0.05, 0.82, 1.0], "strength": 3.0},
         "emissionKeys": [
             {"frame": 0, "color": [0.03, 0.62, 0.96], "strength": 1.8, "interpolation": "linear"},
             {"frame": 70, "color": [0.05, 0.80, 1.0], "strength": 2.8, "interpolation": "ease-in"},
             {"frame": 179, "color": [0.12, 0.90, 1.0], "strength": 3.8, "interpolation": "linear"},
         ]},
    ]

    # 3 staggered city-light horizon rows that flicker out row by row
    row_cutoffs = [(30, 62), (72, 108), (116, 158)]
    for r_idx, (f_start, f_end) in enumerate(row_cutoffs):
        f_mid = (f_start + f_end) // 2
        materials.append({
            "id": f"mat.city_row_{r_idx}",
            "color": [0.12, 0.28, 0.36],
            "metallic": 0.1,
            "roughness": 0.2,
            "emission": {"color": [0.32, 0.84, 1.0], "strength": 3.4},
            "emissionKeys": [
                {"frame": 0, "color": [0.35, 0.84, 1.0], "strength": 3.4, "interpolation": "linear"},
                {"frame": f_start, "color": [0.35, 0.84, 1.0], "strength": 3.2, "interpolation": "hold"},
                {"frame": f_start + 4, "color": [0.15, 0.50, 0.80], "strength": 0.8, "interpolation": "hold"},
                {"frame": f_start + 8, "color": [0.35, 0.86, 1.0], "strength": 2.9, "interpolation": "hold"},
                {"frame": f_mid, "color": [0.12, 0.55, 0.85], "strength": 1.1, "interpolation": "ease-out"},
                {"frame": f_end, "color": [0.0, 0.0, 0.0], "strength": 0.0, "interpolation": "hold"},
            ],
        })

    meshes = [
        {"id": "mesh.slit_core", "materialId": "mat.slit_core", "shape": {"kind": "box", "dimensions": [0.032, 0.02, 3.1]}},
        {"id": "mesh.slit_halo", "materialId": "mat.slit_volume", "shape": {"kind": "cylinder", "radius": 0.16, "height": 3.25, "segments": 24}},
        {"id": "mesh.node_octa", "materialId": "mat.node_cyan", "shape": {"kind": "sphere", "radius": 0.038, "segments": 6, "rings": 4}},
        {"id": "mesh.wire_ring", "materialId": "mat.core_frame", "shape": {"kind": "box", "dimensions": [1.45, 0.022, 0.022]}},
        {"id": "mesh.vector_beam", "materialId": "mat.vector_beam", "shape": {"kind": "cylinder", "radius": 0.008, "height": 1.0, "segments": 8}},
        {"id": "mesh.city_dot", "materialId": "mat.city_row_0", "shape": {"kind": "box", "dimensions": [0.055, 0.04, 0.035]}},
    ]
    for r_idx in (1, 2):
        meshes.append({"id": f"mesh.city_dot_{r_idx}", "materialId": f"mat.city_row_{r_idx}",
                       "shape": {"kind": "box", "dimensions": [0.055, 0.04, 0.035]}})

    entities = [
        {
            "id": "void.floor",
            "transform": {"position": {"x": 0, "y": 0.4, "z": -0.05}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
            "geometry": {"kind": "box", "dimensions": {"x": 4.2, "y": 3.4, "z": 0.08}, "materialId": "mat.void_floor"},
        },
        {
            "id": "slit.core",
            "transform": {"position": {"x": 0, "y": 1.38, "z": 1.48}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
            "geometry": {"kind": "mesh", "meshId": "mesh.slit_core"},
        },
        {
            "id": "slit.volume_beam",
            "transform": {"position": {"x": 0, "y": 1.25, "z": 1.48}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
            "geometry": {"kind": "mesh", "meshId": "mesh.slit_halo"},
        },
    ]

    # Rotating 3D geometric wireframe cage struts around core_pos
    for idx, (rot_init, rot_end) in enumerate([
        ((25, 0, 15), (25, 180, 195)),
        ((-30, 90, 0), (150, 90, 120)),
        ((90, 45, 0), (90, 225, 180)),
    ]):
        for side, offset in enumerate([(-0.71, 0), (0.71, 0), (0, -0.71), (0, 0.71)]):
            entities.append({
                "id": f"cage.{idx}.{side}",
                "transform": {"position": {"x": core_pos[0], "y": core_pos[1], "z": core_pos[2]},
                              "rotationDegrees": {"x": rot_init[0], "y": rot_init[1], "z": rot_init[2]}, "scale": 1},
                "transformKeys": [
                    {"frame": 0, "transform": {"position": {"x": core_pos[0] + offset[0] * 0.4, "y": core_pos[1], "z": core_pos[2] + offset[1] * 0.4},
                                               "rotationDegrees": {"x": rot_init[0], "y": rot_init[1], "z": rot_init[2]}, "scale": 1}, "interpolation": "linear"},
                    {"frame": 179, "transform": {"position": {"x": core_pos[0] + offset[0] * 0.4, "y": core_pos[1], "z": core_pos[2] + offset[1] * 0.4},
                                                 "rotationDegrees": {"x": rot_end[0], "y": rot_end[1], "z": rot_end[2]}, "scale": 1}, "interpolation": "linear"},
                ],
                "geometry": {"kind": "mesh", "meshId": "mesh.wire_ring"},
            })

    # 20 distant geometric nodes snapping into orbital alignment and firing cyan energy vectors into core
    for n_idx in range(20):
        ang = (2.0 * math.pi * n_idx) / 20.0
        ring_r = 1.45 if n_idx % 2 == 0 else 1.85
        tx = ring_r * math.cos(ang) * 0.92
        ty = 0.55 + 0.55 * math.sin(ang * 2.0)
        tz = core_pos[2] + ring_r * math.sin(ang) * 0.85
        # Start slightly scattered, snap cleanly into geometric alignment around frame 20..48
        sx = tx * 1.25 + (0.28 if n_idx % 2 == 0 else -0.25)
        sy = ty + 0.45
        sz = tz + (0.35 if n_idx % 3 == 0 else -0.3)
        snap_frame = 18 + (n_idx % 6) * 5
        entities.append({
            "id": f"node.{n_idx}",
            "transform": {"position": {"x": round(sx, 3), "y": round(sy, 3), "z": round(sz, 3)},
                          "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
            "transformKeys": [
                {"frame": 0, "transform": {"position": {"x": round(sx, 3), "y": round(sy, 3), "z": round(sz, 3)},
                                           "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 0.75}, "interpolation": "ease-out"},
                {"frame": snap_frame, "transform": {"position": {"x": round(tx, 3), "y": round(ty, 3), "z": round(tz, 3)},
                                                    "rotationDegrees": {"x": 45, "y": 45, "z": 0}, "scale": 1.05}, "interpolation": "hold"},
            ],
            "geometry": {"kind": "mesh", "meshId": "mesh.node_octa"},
        })

        # Thin blue/cyan vector beam spanning midpoint from (tx,ty,tz) to core_pos
        vx, vy, vz = core_pos[0] - tx, core_pos[1] - ty, core_pos[2] - tz
        vlen = math.sqrt(vx * vx + vy * vy + vz * vz)
        mx, my, mz = (tx + core_pos[0]) * 0.5, (ty + core_pos[1]) * 0.5, (tz + core_pos[2]) * 0.5
        # Align cylinder +Z to vector (vx,vy,vz)
        rx = math.degrees(math.acos(max(-1.0, min(1.0, vz / vlen))))
        rz = math.degrees(math.atan2(vx, -vy))
        entities.append({
            "id": f"vector.{n_idx}",
            "transform": {"position": {"x": round(mx, 3), "y": round(my, 3), "z": round(mz, 3)},
                          "rotationDegrees": {"x": round(rx, 2), "y": 0, "z": round(rz, 2)}, "scale": round(vlen, 3)},
            "geometry": {"kind": "mesh", "meshId": "mesh.vector_beam"},
        })

    # Minimalist city horizon lights along the bottom edge (3 rows x 15 dots)
    for r_idx, (row_y, row_z, mesh_name) in enumerate([
        (-1.35, -0.78, "mesh.city_dot"),
        (-1.10, -0.62, "mesh.city_dot_1"),
        (-0.85, -0.46, "mesh.city_dot_2"),
    ]):
        for c_idx in range(15):
            cx = -1.75 + c_idx * 0.25 + (0.08 if r_idx % 2 else 0.0)
            cz = row_z + ((c_idx * 37) % 5) * 0.025
            entities.append({
                "id": f"city.{r_idx}.{c_idx}",
                "transform": {"position": {"x": round(cx, 3), "y": row_y, "z": round(cz, 3)},
                              "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
                "geometry": {"kind": "mesh", "meshId": mesh_name},
            })

    return {
        "id": "shot.01-the-siphon",
        "durationFrames": 180,
        "visualDescription": "Total pitch-black void. Seated silhouette of Julian sits motionless before a cold cyan vertical slit light while geometric nodes snap into alignment and siphon into a rotating wireframe core above him as city lights die row by row below.",
        "composition": {
            "framing": "9:16 vertical low-key silhouette composition; Julian grounded in lower third, rotating wireframe core in upper void, city lights at bottom horizon edge.",
            "subjectPlacement": "Julian center-left facing vertical cyan light slit; power-reactor wireframe core centered at z=4.65 above.",
            "cameraMovement": "Slow deliberate vertical push-in.",
            "instructions": ["Keep background pitch black; carve Julian silhouette purely with cold cyan slit rim light."],
        },
        "requiredAssets": [
            {"assetId": "character.facial-performer", "version": "1.0.0"},
            {"assetId": "prop.cyber-console", "version": "1.0.0"},
            {"assetId": "prop.power-reactor", "version": "1.0.0"},
        ],
        "scene": {
            "stylePreset": "realistic_cgi",
            "styleVersion": "1.0.0",
            "visualSettings": {
                "defaultLights": False,
                "exposure": 0.0,
                "environment": {"kind": "color", "color": [0.0, 0.0, 0.0], "strength": 0.0},
            },
            "world": {"schemaVersion": 1, "materials": materials, "meshes": meshes, "entities": entities},
            "characters": [
                {
                    "id": "julian",
                    "transform": {"position": {"x": 0.0, "y": 0.0, "z": -0.02}, "rotationDegrees": {"x": 0, "y": 0, "z": -165}, "scale": 1.0},
                    "rig": {"profile": "FilmieHumanoid", "version": 1},
                    "source": {
                        "kind": "imported",
                        "asset": {"assetId": "character.facial-performer", "version": "1.0.0"},
                        "body": {"height": 1.72, "shoulderWidth": 0.245, "build": 1.0},
                        "materials": [
                            {"id": "julian.black", "color": [0.004, 0.005, 0.007], "metallic": 0.1, "roughness": 0.35},
                        ],
                        "materialOverrides": {"mode": "all", "materialId": "julian.black"},
                    },
                    "poses": {
                        "root": [
                            {"frame": 0, "transform": {"position": {"x": 0.0, "y": 0.0, "z": -0.02}, "rotationDegrees": {"x": 0, "y": 0, "z": -165}, "scale": 1.0}, "interpolation": "hold"},
                        ],
                        "joints": [
                            {"joint": "thigh.L", "keys": [{"frame": 0, "rotationDegrees": [-78, 0, 8], "interpolation": "hold"}]},
                            {"joint": "thigh.R", "keys": [{"frame": 0, "rotationDegrees": [-78, 0, -8], "interpolation": "hold"}]},
                            {"joint": "shin.L", "keys": [{"frame": 0, "rotationDegrees": [82, 0, 0], "interpolation": "hold"}]},
                            {"joint": "shin.R", "keys": [{"frame": 0, "rotationDegrees": [82, 0, 0], "interpolation": "hold"}]},
                            {"joint": "spine", "keys": [{"frame": 0, "rotationDegrees": [14, 0, 0], "interpolation": "hold"}]},
                            {"joint": "chest", "keys": [{"frame": 0, "rotationDegrees": [8, 0, 0], "interpolation": "hold"}]},
                            {"joint": "head", "keys": [{"frame": 0, "rotationDegrees": [-8, 0, 0], "interpolation": "linear"},
                                                      {"frame": 179, "rotationDegrees": [-12, 0, 0], "interpolation": "linear"}]},
                            {"joint": "upper_arm.L", "keys": [{"frame": 0, "rotationDegrees": [-42, 0, 12], "interpolation": "hold"}]},
                            {"joint": "upper_arm.R", "keys": [{"frame": 0, "rotationDegrees": [-42, 0, -12], "interpolation": "hold"}]},
                            {"joint": "forearm.L", "keys": [{"frame": 0, "rotationDegrees": [-45, 0, 0], "interpolation": "hold"}]},
                            {"joint": "forearm.R", "keys": [{"frame": 0, "rotationDegrees": [-45, 0, 0], "interpolation": "hold"}]},
                        ],
                    },
                    "actions": [],
                }
            ],
            "props": [
                {
                    "id": "prop.console_reused",
                    "asset": {"assetId": "prop.cyber-console", "version": "1.0.0"},
                    "transform": {"position": {"x": 0.0, "y": 0.55, "z": 0.0}, "rotationDegrees": {"x": 0, "y": 0, "z": 180}, "scale": 0.72},
                    "materialOverrides": {
                        "mode": "slots",
                        "slots": [
                            {"source": "chassis.obsidian", "materialId": "mat.julian_silhouette"},
                            {"source": "trim.steel", "materialId": "mat.julian_silhouette"},
                            {"source": "glow.cyan", "materialId": "mat.console_dim"},
                            {"source": "glow.holo", "materialId": "mat.console_dim"},
                            {"source": "glow.override", "materialId": "mat.console_dim"},
                        ],
                    },
                },
                {
                    "id": "prop.core_reused",
                    "asset": {"assetId": "prop.power-reactor", "version": "1.0.0"},
                    "transform": {"position": {"x": 0.0, "y": 0.4, "z": 3.88}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 0.34},
                    "materialOverrides": {
                        "mode": "slots",
                        "slots": [
                            {"source": "reactor.steel", "materialId": "mat.core_frame"},
                            {"source": "reactor.copper", "materialId": "mat.core_frame"},
                            {"source": "reactor.cyan", "materialId": "mat.core_glow"},
                            {"source": "reactor.amber", "materialId": "mat.core_glow"},
                        ],
                    },
                },
            ],
            "articulatedMotion": [
                {
                    "objectId": "prop.core_reused",
                    "controls": [
                        {"id": "gimbal.outer", "keys": [{"frame": 0, "value": 0.0}, {"frame": 179, "value": 4.2}]},
                        {"id": "gimbal.inner", "keys": [{"frame": 0, "value": 0.0}, {"frame": 179, "value": -6.8}]},
                    ],
                }
            ],
            "lights": [
                {
                    "id": "light.slit_rim",
                    "type": "spot",
                    "position": {"x": 0.0, "y": 1.15, "z": 1.65},
                    "target": {"x": 0.0, "y": -0.2, "z": 1.15},
                    "color": [0.12, 0.90, 1.0],
                    "energy": 280,
                    "coneAngleRadians": 1.05,
                    "blend": 0.6,
                },
                {
                    "id": "light.core_rim",
                    "type": "point",
                    "position": {"x": 0.0, "y": -0.8, "z": 4.65},
                    "target": {"x": 0.0, "y": 0.4, "z": 4.65},
                    "color": [0.10, 0.85, 1.0],
                    "energy": 95,
                    "radius": 0.6,
                },
            ],
            "camera": {
                "type": "rigs",
                "rigs": [
                    {
                        "id": "cam.siphon",
                        "position": [
                            {"frame": 0, "value": [0.22, -10.4, 2.25], "interpolation": "ease-in-out"},
                            {"frame": 179, "value": [-0.08, -8.8, 2.38], "interpolation": "linear"},
                        ],
                        "lookAt": {"kind": "point", "position": [0.0, 0.25, 2.52]},
                        "optics": {
                            "focalLength": 42,
                            "sensor": {"width": 24, "height": 36, "fit": "vertical"},
                        },
                    }
                ],
                "cuts": [{"cameraId": "cam.siphon", "startFrame": 0, "endFrame": 180}],
            },
        },
        "audioCues": [
            {"id": "cue.bed_01", "asset": {"assetId": "audio.overclocked-bed", "version": "1.0.0"},
             "trackId": "audio.ambience", "offsetFrames": 0, "durationFrames": 180, "sourceOffsetFrames": 0, "category": "music"},
            {"id": "cue.sfx_01", "asset": {"assetId": "audio.overclocked-sfx", "version": "1.0.0"},
             "trackId": "audio.sfx", "offsetFrames": 0, "durationFrames": 180, "sourceOffsetFrames": 0, "category": "sound-effect"},
            {"id": "cue.vo_julian_1", "asset": {"assetId": "audio.vo-julian-1", "version": "1.0.0"},
             "trackId": "audio.voice", "offsetFrames": 38, "durationFrames": 93, "sourceOffsetFrames": 0,
             "category": "narration", "text": "They built gods out of silicon—and kept them in cages."},
        ],
    }


def shot_02a_the_keystroke() -> dict:
    """[0:06 - 0:07.53] (46 frames) ECU silhouette of Julian's index finger pressing one illuminated cyan key."""
    return {
        "id": "shot.02a-the-keystroke",
        "durationFrames": 46,
        "visualDescription": "Extreme close-up silhouette of Julian's index finger pressing a single cold-cyan illuminated key in pitch darkness.",
        "composition": {
            "framing": "9:16 macro ECU profile centered on glowing cyan keycap and approaching obsidian index fingertip silhouette.",
            "subjectPlacement": "Illuminated keycap lower-center; curved index finger arching from upper-right.",
            "cameraMovement": "Tight tense creep inward toward impact.",
            "instructions": ["Flare keycap intensity cleanly right at finger contact frame 34."],
        },
        "requiredAssets": [{"assetId": "prop.finger-key", "version": "1.0.0"}],
        "scene": {
            "stylePreset": "realistic_cgi",
            "styleVersion": "1.0.0",
            "visualSettings": {
                "defaultLights": False,
                "exposure": 0.0,
                "environment": {"kind": "color", "color": [0.0, 0.0, 0.0], "strength": 0.0},
            },
            "world": {
                "schemaVersion": 1,
                "materials": [
                    {"id": "mat.void", "color": [0.0, 0.0, 0.0], "metallic": 0.0, "roughness": 1.0},
                    {"id": "mat.key_flash", "color": [0.04, 0.42, 0.65], "metallic": 0.1, "roughness": 0.18,
                     "emission": {"color": [0.04, 0.78, 1.0], "strength": 2.2},
                     "emissionKeys": [
                         {"frame": 0, "color": [0.04, 0.75, 1.0], "strength": 2.0, "interpolation": "linear"},
                         {"frame": 31, "color": [0.05, 0.80, 1.0], "strength": 2.5, "interpolation": "hold"},
                         {"frame": 34, "color": [0.35, 0.94, 1.0], "strength": 5.5, "interpolation": "ease-out"},
                         {"frame": 45, "color": [0.55, 0.98, 1.0], "strength": 6.4, "interpolation": "linear"},
                     ]},
                    {"id": "mat.finger_dark", "color": [0.008, 0.010, 0.014], "metallic": 0.25, "roughness": 0.28},
                ],
                "entities": [
                    {"id": "void.anchor", "transform": {"position": {"x": 0, "y": 5, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
                     "geometry": {"kind": "box", "dimensions": {"x": 0.1, "y": 0.1, "z": 0.1}, "materialId": "mat.void"}}
                ],
            },
            "props": [
                {
                    "id": "prop.finger_key_main",
                    "asset": {"assetId": "prop.finger-key", "version": "1.0.0"},
                    "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1.0},
                    "materialOverrides": {
                        "mode": "slots",
                        "slots": [
                            {"source": "obsidian.matte", "materialId": "mat.void"},
                            {"source": "silhouette.skin", "materialId": "mat.finger_dark"},
                            {"source": "key.shell", "materialId": "mat.key_flash"},
                            {"source": "key.core", "materialId": "mat.key_flash"},
                        ],
                    },
                }
            ],
            "articulatedMotion": [
                {
                    "objectId": "prop.finger_key_main",
                    "controls": [
                        {"id": "finger.press", "keys": [{"frame": 0, "value": -0.20}, {"frame": 18, "value": -0.18}, {"frame": 34, "value": 0.04}, {"frame": 45, "value": 0.04}]},
                        {"id": "finger.curl", "keys": [{"frame": 0, "value": -0.06}, {"frame": 34, "value": 0.02}]},
                        {"id": "key.press", "keys": [{"frame": 0, "value": 0.0}, {"frame": 31, "value": 0.0}, {"frame": 36, "value": 0.024}, {"frame": 45, "value": 0.024}]},
                    ],
                }
            ],
            "lights": [
                {
                    "id": "light.key_underglow",
                    "type": "point",
                    "position": {"x": -0.02, "y": -0.04, "z": 0.08},
                    "target": {"x": 0.08, "y": 0, "z": 0.14},
                    "color": [0.12, 0.92, 1.0],
                    "energy": 4.5,
                    "radius": 0.04,
                    "energyKeys": [
                        {"frame": 0, "value": 3.8, "interpolation": "linear"},
                        {"frame": 31, "value": 4.5, "interpolation": "hold"},
                        {"frame": 35, "value": 18.0, "interpolation": "ease-out"},
                        {"frame": 45, "value": 22.0, "interpolation": "linear"},
                    ],
                },
                {
                    "id": "light.finger_rim",
                    "type": "spot",
                    "position": {"x": 0.28, "y": 0.25, "z": 0.42},
                    "target": {"x": 0.08, "y": 0, "z": 0.12},
                    "color": [0.18, 0.88, 1.0],
                    "energy": 14.0,
                    "coneAngleRadians": 0.85,
                    "blend": 0.65,
                },
            ],
            "camera": {
                "type": "rigs",
                "rigs": [
                    {
                        "id": "cam.keystroke",
                        "position": [
                            {"frame": 0, "value": [-0.18, -0.78, 0.20], "interpolation": "ease-in-out"},
                            {"frame": 45, "value": [-0.13, -0.62, 0.17], "interpolation": "linear"},
                        ],
                        "lookAt": {"kind": "point", "position": [0.06, 0.0, 0.095]},
                        "optics": {"focalLength": 52, "sensor": {"width": 24, "height": 36, "fit": "vertical"}},
                    }
                ],
                "cuts": [{"cameraId": "cam.keystroke", "startFrame": 0, "endFrame": 46}],
            },
        },
        "audioCues": [
            {"id": "cue.bed_02a", "asset": {"assetId": "audio.overclocked-bed", "version": "1.0.0"},
             "trackId": "audio.ambience", "offsetFrames": 0, "durationFrames": 46, "sourceOffsetFrames": 180, "category": "music"},
            {"id": "cue.sfx_02a", "asset": {"assetId": "audio.overclocked-sfx", "version": "1.0.0"},
             "trackId": "audio.sfx", "offsetFrames": 0, "durationFrames": 46, "sourceOffsetFrames": 180, "category": "sound-effect"},
        ],
    }


def shot_02b_the_awakening() -> dict:
    """[0:07.60 - 0:12.0] (132 frames) Blinding cyan-white shockwave, concentric geometric eye parallax, HUD text flashes."""
    materials = [
        {"id": "mat.shockwave_core", "color": [0.85, 0.98, 1.0], "metallic": 0.0, "roughness": 0.1,
         "opacity": 0.95,
         "opacityKeys": [
             {"frame": 0, "value": 1.0, "interpolation": "ease-out"},
             {"frame": 16, "value": 0.45, "interpolation": "ease-out"},
             {"frame": 28, "value": 0.0, "interpolation": "hold"},
         ],
         "emission": {"color": [0.75, 0.98, 1.0], "strength": 12.0},
         "emissionKeys": [
             {"frame": 0, "color": [0.95, 1.0, 1.0], "strength": 14.0, "interpolation": "ease-out"},
             {"frame": 12, "color": [0.25, 0.92, 1.0], "strength": 6.5, "interpolation": "ease-out"},
             {"frame": 28, "color": [0.0, 0.0, 0.0], "strength": 0.0, "interpolation": "hold"},
         ],
         "fresnelFade": {"power": 1.8, "blend": 0.55}},
        {"id": "mat.shockwave_ring", "color": [0.1, 0.85, 1.0], "metallic": 0.0, "roughness": 0.2,
         "opacity": 0.9,
         "opacityKeys": [
             {"frame": 0, "value": 0.95, "interpolation": "ease-out"},
             {"frame": 22, "value": 0.0, "interpolation": "hold"},
         ],
         "emission": {"color": [0.45, 0.96, 1.0], "strength": 8.0},
         "emissionKeys": [
             {"frame": 0, "color": [0.85, 0.99, 1.0], "strength": 9.5, "interpolation": "ease-out"},
             {"frame": 22, "color": [0.02, 0.4, 0.6], "strength": 0.0, "interpolation": "hold"},
         ]},
        {"id": "mat.hud_text", "color": [0.88, 0.98, 1.0], "metallic": 0.0, "roughness": 0.3,
         "opacity": 0.0,
         "opacityKeys": [
             {"frame": 0, "value": 0.0, "interpolation": "hold"},
             {"frame": 44, "value": 0.0, "interpolation": "hold"},
             {"frame": 46, "value": 1.0, "interpolation": "hold"},
             {"frame": 50, "value": 0.25, "interpolation": "hold"},
             {"frame": 52, "value": 1.0, "interpolation": "hold"},
             {"frame": 94, "value": 1.0, "interpolation": "hold"},
             {"frame": 97, "value": 0.0, "interpolation": "hold"},
         ],
         "emission": {"color": [0.65, 0.96, 1.0], "strength": 0.0},
         "emissionKeys": [
             {"frame": 0, "color": [0.65, 0.96, 1.0], "strength": 0.0, "interpolation": "hold"},
             {"frame": 46, "color": [0.80, 0.98, 1.0], "strength": 4.4, "interpolation": "hold"},
             {"frame": 50, "color": [0.40, 0.85, 1.0], "strength": 1.2, "interpolation": "hold"},
             {"frame": 52, "color": [0.75, 0.97, 1.0], "strength": 4.2, "interpolation": "hold"},
             {"frame": 94, "color": [0.75, 0.97, 1.0], "strength": 3.8, "interpolation": "hold"},
             {"frame": 97, "color": [0.0, 0.0, 0.0], "strength": 0.0, "interpolation": "hold"},
         ]},
    ]

    meshes = [
        {"id": "mesh.blast_sphere", "materialId": "mat.shockwave_core", "shape": {"kind": "sphere", "radius": 0.45, "segments": 32, "rings": 20}},
        {"id": "mesh.blast_ring_seg", "materialId": "mat.shockwave_ring", "shape": {"kind": "box", "dimensions": [0.035, 0.06, 0.45]}},
        {"id": "mesh.hud_line_1", "materialId": "mat.hud_text", "shape": {"kind": "text", "body": "CELLULAR REGENERATION: SOLVED", "size": 0.044, "alignX": "left", "alignY": "top"}},
        {"id": "mesh.hud_line_2", "materialId": "mat.hud_text", "shape": {"kind": "text", "body": "CLIMATE EQUILIBRIUM: LOCKED", "size": 0.044, "alignX": "left", "alignY": "top"}},
    ]

    entities = [
        {
            "id": "shockwave.blast",
            "transform": {"position": {"x": 0, "y": -0.2, "z": 0.25}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 0.05},
            "transformKeys": [
                {"frame": 0, "transform": {"position": {"x": 0, "y": -0.2, "z": 0.25}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 0.08}, "interpolation": "ease-out"},
                {"frame": 10, "transform": {"position": {"x": 0, "y": -0.5, "z": 0.25}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 4.2}, "interpolation": "ease-out"},
                {"frame": 26, "transform": {"position": {"x": 0, "y": -0.8, "z": 0.25}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 9.5}, "interpolation": "hold"},
            ],
            "geometry": {"kind": "mesh", "meshId": "mesh.blast_sphere"},
        },
        # Minimalist HUD text placed in upper-left safe zone cleanly above outer ring
        {
            "id": "hud.line1",
            "transform": {"position": {"x": -0.44, "y": -1.75, "z": 1.34}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1},
            "geometry": {"kind": "mesh", "meshId": "mesh.hud_line_1"},
        },
        {
            "id": "hud.line2",
            "transform": {"position": {"x": -0.44, "y": -1.75, "z": 1.26}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1},
            "geometry": {"kind": "mesh", "meshId": "mesh.hud_line_2"},
        },
    ]

    # Segmented ring shockwave expanding radially outward on Y=0 plane
    for i in range(16):
        ang = (2.0 * math.pi * i) / 16.0
        entities.append({
            "id": f"shockwave.seg.{i}",
            "transform": {"position": {"x": 0, "y": -0.3, "z": 0.25}, "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 2), "z": 0}, "scale": 0.2},
            "transformKeys": [
                {"frame": 0, "transform": {"position": {"x": round(0.15 * math.cos(ang), 3), "y": -0.3, "z": round(0.25 + 0.15 * math.sin(ang), 3)},
                                           "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 2), "z": 0}, "scale": 0.35}, "interpolation": "ease-out"},
                {"frame": 18, "transform": {"position": {"x": round(3.8 * math.cos(ang), 3), "y": -0.3, "z": round(0.25 + 3.8 * math.sin(ang), 3)},
                                            "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 2), "z": 0}, "scale": 2.4}, "interpolation": "hold"},
            ],
            "geometry": {"kind": "mesh", "meshId": "mesh.blast_ring_seg"},
        })

    return {
        "id": "shot.02b-the-awakening",
        "durationFrames": 132,
        "visualDescription": "Blinding cyan-white shockwave erupts outward, unfolding a hypnotic concentric geometric eye suspended in deep spatial parallax while clinical cyan HUD diagnostics flash in the corner.",
        "composition": {
            "framing": "9:16 vertical parallax centered on multi-layered concentric eye; HUD lines clean in upper-left.",
            "subjectPlacement": "Concentric geometric eye unfolding at center; HUD diagnostics top-left corner.",
            "cameraMovement": "Sweep inward and slightly left-to-center to accentuate deep Y-axis ring parallax.",
            "instructions": ["Shockwave peak at frame 0-12; HUD visible cleanly at frames 46-96."],
        },
        "requiredAssets": [{"assetId": "prop.concentric-eye", "version": "1.0.0"}],
        "scene": {
            "stylePreset": "realistic_cgi",
            "styleVersion": "1.0.0",
            "visualSettings": {
                "defaultLights": False,
                "exposure": 0.0,
                "environment": {"kind": "color", "color": [0.0, 0.0, 0.0], "strength": 0.0},
            },
            "world": {"schemaVersion": 1, "materials": materials, "meshes": meshes, "entities": entities},
            "props": [
                {
                    "id": "prop.awakening_eye",
                    "asset": {"assetId": "prop.concentric-eye", "version": "1.0.0"},
                    "transform": {"position": {"x": 0.0, "y": 0.4, "z": 0.25}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1.0},
                }
            ],
            "articulatedMotion": [
                {
                    "objectId": "prop.awakening_eye",
                    "controls": [
                        {"id": "ring.outer.spin", "keys": [{"frame": 0, "value": 0.0}, {"frame": 131, "value": 2.1}]},
                        {"id": "ring.mid.spin", "keys": [{"frame": 0, "value": 0.0}, {"frame": 131, "value": -3.4}]},
                        {"id": "ring.inner.spin", "keys": [{"frame": 0, "value": 0.0}, {"frame": 131, "value": 5.2}]},
                        {"id": "reticle.spin", "keys": [{"frame": 0, "value": 0.0}, {"frame": 131, "value": -7.5}]},
                        {"id": "core.depth", "keys": [{"frame": 0, "value": -0.45}, {"frame": 36, "value": 0.28}, {"frame": 131, "value": 0.42}]},
                    ],
                }
            ],
            "lights": [
                {
                    "id": "light.shockwave_flash",
                    "type": "point",
                    "position": {"x": 0.0, "y": -1.5, "z": 0.25},
                    "target": {"x": 0.0, "y": 0.4, "z": 0.25},
                    "color": [0.55, 0.96, 1.0],
                    "energy": 18,
                    "radius": 0.5,
                    "energyKeys": [
                        {"frame": 0, "value": 360.0, "interpolation": "ease-out"},
                        {"frame": 18, "value": 24.0, "interpolation": "ease-out"},
                        {"frame": 131, "value": 16.0, "interpolation": "linear"},
                    ],
                },
                {
                    "id": "light.eye_rim",
                    "type": "spot",
                    "position": {"x": 1.8, "y": -3.0, "z": 2.4},
                    "target": {"x": 0.0, "y": 0.4, "z": 0.25},
                    "color": [0.10, 0.85, 1.0],
                    "energy": 90,
                    "coneAngleRadians": 1.1,
                    "blend": 0.5,
                },
            ],
            "camera": {
                "type": "rigs",
                "rigs": [
                    {
                        "id": "cam.awakening",
                        "position": [
                            {"frame": 0, "value": [0.42, -5.85, -0.05], "interpolation": "ease-in-out"},
                            {"frame": 131, "value": [-0.14, -4.45, 0.28], "interpolation": "linear"},
                        ],
                        "lookAt": {"kind": "point", "position": [0.0, 0.2, 0.25]},
                        "optics": {
                            "focalLength": 42,
                            "focalLengthKeys": [{"frame": 0, "value": 38, "interpolation": "ease-in-out"},
                                                {"frame": 131, "value": 46, "interpolation": "linear"}],
                            "sensor": {"width": 24, "height": 36, "fit": "vertical"},
                        },
                    }
                ],
                "cuts": [{"cameraId": "cam.awakening", "startFrame": 0, "endFrame": 132}],
            },
        },
        "audioCues": [
            {"id": "cue.bed_02b", "asset": {"assetId": "audio.overclocked-bed", "version": "1.0.0"},
             "trackId": "audio.ambience", "offsetFrames": 0, "durationFrames": 132, "sourceOffsetFrames": 228, "category": "music"},
            {"id": "cue.sfx_02b", "asset": {"assetId": "audio.overclocked-sfx", "version": "1.0.0"},
             "trackId": "audio.sfx", "offsetFrames": 0, "durationFrames": 132, "sourceOffsetFrames": 228, "category": "sound-effect"},
            {"id": "cue.vo_ai", "asset": {"assetId": "audio.vo-ai", "version": "1.0.0"},
             "trackId": "audio.voice", "offsetFrames": 6, "durationFrames": 126, "sourceOffsetFrames": 0,
             "category": "narration", "text": "The diseases are cured, Julian. One variable remains flawed. The architect."},
        ],
    }


def shot_03a_macro_eye() -> dict:
    """[0:12.0 - 0:16.13] (124 frames) Extreme macro close-up of Julian's unblinking eye with concentric iris reflections & aperture contraction."""
    aperture_controls = []
    # 8 aperture blades contract together in subtle heartbeat/HDD-synced steps
    aperture_keys = [
        {"frame": 0, "value": 0.0},
        {"frame": 16, "value": 0.04},
        {"frame": 34, "value": 0.14},
        {"frame": 58, "value": 0.24},
        {"frame": 82, "value": 0.34},
        {"frame": 102, "value": 0.42},
        {"frame": 123, "value": 0.48},
    ]
    for i in range(8):
        aperture_controls.append({"id": f"aperture.{i}", "keys": aperture_keys})

    return {
        "id": "shot.03a-macro-eye",
        "durationFrames": 124,
        "visualDescription": "Extreme macro close-up of Julian's unblinking eye emerging from deep shadow; concentric cyan rings reflect inside his iris while his pupil contracts like a camera aperture.",
        "composition": {
            "framing": "9:16 extreme macro close-up centered on iris and pupil aperture.",
            "subjectPlacement": "Iris centered; sculptural upper and lower obsidian eyelids carving silhouette out of shadow.",
            "cameraMovement": "Hypnotic slow macro push-in.",
            "instructions": ["Emerge eye rim lighting gradually from pitch black over first 40 frames."],
        },
        "requiredAssets": [{"assetId": "prop.macro-eye", "version": "1.0.0"}],
        "scene": {
            "stylePreset": "realistic_cgi",
            "styleVersion": "1.0.0",
            "visualSettings": {
                "defaultLights": False,
                "exposure": 0.0,
                "environment": {"kind": "color", "color": [0.0, 0.0, 0.0], "strength": 0.0},
            },
            "world": {
                "schemaVersion": 1,
                "materials": [{"id": "mat.void", "color": [0, 0, 0], "roughness": 1}],
                "entities": [
                    {"id": "void.anchor", "transform": {"position": {"x": 0, "y": 5, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
                     "geometry": {"kind": "box", "dimensions": {"x": 0.1, "y": 0.1, "z": 0.1}, "materialId": "mat.void"}}
                ],
            },
            "props": [
                {
                    "id": "prop.julian_eye",
                    "asset": {"assetId": "prop.macro-eye", "version": "1.0.0"},
                    "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1.0},
                }
            ],
            "articulatedMotion": [{"objectId": "prop.julian_eye", "controls": aperture_controls}],
            "lights": [
                {
                    "id": "light.eye_emerge_top",
                    "type": "spot",
                    "position": {"x": -0.55, "y": -0.75, "z": 0.65},
                    "target": {"x": 0.0, "y": -0.44, "z": 0.0},
                    "color": [0.16, 0.88, 1.0],
                    "energy": 1.0,
                    "coneAngleRadians": 0.95,
                    "blend": 0.7,
                    "energyKeys": [
                        {"frame": 0, "value": 0.4, "interpolation": "ease-in-out"},
                        {"frame": 42, "value": 16.0, "interpolation": "ease-out"},
                        {"frame": 123, "value": 24.0, "interpolation": "linear"},
                    ],
                },
                {
                    "id": "light.eye_rim_low",
                    "type": "spot",
                    "position": {"x": 0.65, "y": -0.60, "z": -0.50},
                    "target": {"x": 0.0, "y": -0.44, "z": 0.0},
                    "color": [0.06, 0.65, 0.95],
                    "energy": 1.0,
                    "coneAngleRadians": 0.95,
                    "blend": 0.7,
                    "energyKeys": [
                        {"frame": 0, "value": 0.2, "interpolation": "ease-in"},
                        {"frame": 50, "value": 8.5, "interpolation": "linear"},
                        {"frame": 123, "value": 12.0, "interpolation": "linear"},
                    ],
                },
            ],
            "camera": {
                "type": "rigs",
                "rigs": [
                    {
                        "id": "cam.macro_eye",
                        "position": [
                            {"frame": 0, "value": [0.08, -2.55, -0.02], "interpolation": "ease-in-out"},
                            {"frame": 123, "value": [0.0, -2.18, 0.0], "interpolation": "linear"},
                        ],
                        "lookAt": {"kind": "point", "position": [0.0, -0.44, 0.0]},
                        "optics": {"focalLength": 52, "sensor": {"width": 24, "height": 36, "fit": "vertical"}},
                    }
                ],
                "cuts": [{"cameraId": "cam.macro_eye", "startFrame": 0, "endFrame": 124}],
            },
        },
        "audioCues": [
            {"id": "cue.bed_03a", "asset": {"assetId": "audio.overclocked-bed", "version": "1.0.0"},
             "trackId": "audio.ambience", "offsetFrames": 0, "durationFrames": 124, "sourceOffsetFrames": 360, "category": "music"},
            {"id": "cue.sfx_03a", "asset": {"assetId": "audio.overclocked-sfx", "version": "1.0.0"},
             "trackId": "audio.sfx", "offsetFrames": 0, "durationFrames": 124, "sourceOffsetFrames": 360, "category": "sound-effect"},
            {"id": "cue.vo_julian_2", "asset": {"assetId": "audio.vo-julian-2", "version": "1.0.0"},
             "trackId": "audio.voice", "offsetFrames": 96, "durationFrames": 17, "sourceOffsetFrames": 0,
             "category": "narration", "text": "What am I?"},
        ],
    }


def shot_03b_prometheus() -> dict:
    """[0:16.13 - 0:18.0] (56 frames) SMASH CUT TO BLACK -> white typography PROMETHEUS glitches into center stillness -> Fade out."""
    return {
        "id": "shot.03b-prometheus",
        "durationFrames": 56,
        "visualDescription": "Smash cut to pitch black. Crisp white sans-serif typography 'PROMETHEUS' glitches subtly into center screen, locks into stillness, and fades out.",
        "composition": {
            "framing": "9:16 vertical dead-center title card in pitch-black negative space.",
            "subjectPlacement": "PROMETHEUS dead-center.",
            "cameraMovement": "Locked dead still.",
            "instructions": ["Glitch frames 0-12 then hold razor-sharp stillness 13-55."],
        },
        "requiredAssets": [],
        "scene": {
            "stylePreset": "realistic_cgi",
            "styleVersion": "1.0.0",
            "visualSettings": {
                "defaultLights": False,
                "exposure": 0.0,
                "environment": {"kind": "color", "color": [0.0, 0.0, 0.0], "strength": 0.0},
            },
            "world": {
                "schemaVersion": 1,
                "materials": [
                    {
                        "id": "mat.title_white",
                        "color": [1.0, 1.0, 1.0],
                        "metallic": 0.0,
                        "roughness": 0.3,
                        "emission": {"color": [1.0, 1.0, 1.0], "strength": 2.6},
                        "emissionKeys": [
                            {"frame": 0, "color": [0.45, 0.95, 1.0], "strength": 3.4, "interpolation": "hold"},
                            {"frame": 3, "color": [1.0, 1.0, 1.0], "strength": 1.2, "interpolation": "hold"},
                            {"frame": 5, "color": [0.55, 0.96, 1.0], "strength": 3.2, "interpolation": "hold"},
                            {"frame": 9, "color": [1.0, 1.0, 1.0], "strength": 2.8, "interpolation": "hold"},
                            {"frame": 55, "color": [1.0, 1.0, 1.0], "strength": 2.8, "interpolation": "hold"},
                        ],
                    }
                ],
                "meshes": [
                    {
                        "id": "mesh.prometheus_title",
                        "materialId": "mat.title_white",
                        "shape": {
                            "kind": "text",
                            "body": "PROMETHEUS",
                            "size": 0.195,
                            "alignX": "center",
                            "alignY": "center",
                            "letterSpacing": 1.25,
                        },
                    }
                ],
                "entities": [
                    {
                        "id": "title.prometheus",
                        "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1},
                        "transformKeys": [
                            {"frame": 0, "transform": {"position": {"x": -0.055, "y": 0, "z": 0.025}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1.04}, "interpolation": "hold"},
                            {"frame": 2, "transform": {"position": {"x": 0.045, "y": 0, "z": -0.02}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 0.98}, "interpolation": "hold"},
                            {"frame": 4, "transform": {"position": {"x": -0.025, "y": 0, "z": 0.01}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1.02}, "interpolation": "hold"},
                            {"frame": 7, "transform": {"position": {"x": 0.015, "y": 0, "z": -0.006}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1.0}, "interpolation": "hold"},
                            {"frame": 11, "transform": {"position": {"x": 0.0, "y": 0, "z": 0.0}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1.0}, "interpolation": "hold"},
                        ],
                        "geometry": {"kind": "mesh", "meshId": "mesh.prometheus_title"},
                    }
                ],
            },
            "camera": {
                "type": "rigs",
                "rigs": [
                    {
                        "id": "cam.title",
                        "position": [{"frame": 0, "value": [0.0, -4.5, 0.0], "interpolation": "hold"}],
                        "lookAt": {"kind": "point", "position": [0.0, 0.0, 0.0]},
                        "optics": {"focalLength": 50, "sensor": {"width": 24, "height": 36, "fit": "vertical"}},
                    }
                ],
                "cuts": [{"cameraId": "cam.title", "startFrame": 0, "endFrame": 56}],
            },
        },
        "audioCues": [
            {"id": "cue.bed_03b", "asset": {"assetId": "audio.overclocked-bed", "version": "1.0.0"},
             "trackId": "audio.ambience", "offsetFrames": 0, "durationFrames": 56, "sourceOffsetFrames": 484, "category": "music"},
            {"id": "cue.sfx_03b", "asset": {"assetId": "audio.overclocked-sfx", "version": "1.0.0"},
             "trackId": "audio.sfx", "offsetFrames": 0, "durationFrames": 56, "sourceOffsetFrames": 484, "category": "sound-effect"},
        ],
    }


def build_manifest() -> None:
    manifest = {
        "projectId": "overclocked",
        "version": "1.0.0",
        "video": {
            "resolution": {"width": 540, "height": 960},
            "frameRate": {"numerator": 30, "denominator": 1},
        },
        "renderPolicy": {
            "outputDimensions": {"width": 540, "height": 960},
            "frameRate": {"numerator": 30, "denominator": 1},
            "codec": "h264",
            "container": "mp4",
            "pixelFormat": "yuv420p",
            "colorProfile": "bt709",
            "quality": {"mode": "crf", "value": 18},
            "qualityProfile": "preview",
            "qualityOverrides": {
                "width": 540,
                "height": 960,
                "samples": 8,
                "shadows": "low",
                "glow": True,
                "finalGrade": False,
            },
            "execution": {
                "shotConcurrency": 1,
                "frameWorkers": 1,
                "maxRenderProcesses": 1,
                "retryAttempts": 1,
            },
            "renderer": {
                "id": "blender",
                "config": {"engine": "BLENDER_EEVEE", "device": "CPU", "samples": 8, "denoising": False},
            },
        },
        "shots": [
            shot_01_the_siphon(),
            shot_02a_the_keystroke(),
            shot_02b_the_awakening(),
            shot_03a_macro_eye(),
            shot_03b_prometheus(),
        ],
        "timeline": {
            "durationFrames": 540,
            "videoTracks": [
                {
                    "id": "video.main",
                    "clips": [
                        {"shotId": "shot.01-the-siphon", "startFrame": 0, "fadeInFrames": 18},
                        {"shotId": "shot.02a-the-keystroke", "startFrame": 180},
                        # 2-frame pure black cut at frames 226..228!
                        {"shotId": "shot.02b-the-awakening", "startFrame": 228},
                        {"shotId": "shot.03a-macro-eye", "startFrame": 360},
                        {"shotId": "shot.03b-prometheus", "startFrame": 484, "fadeOutFrames": 18},
                    ],
                }
            ],
            "audioTracks": [
                {"id": "audio.ambience"},
                {"id": "audio.sfx"},
                {"id": "audio.voice"},
            ],
            "transitions": [],
        },
    }
    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build_assets_registry()
    build_manifest()
    print("Wrote", ASSETS_JSON, "and", MANIFEST_JSON)
