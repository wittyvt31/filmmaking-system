"""Generate procedural articulated 3D asset definitions for OVERCLOCKED."""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEF_DIR = ROOT / "definitions"


def write_def(name: str, data: dict) -> Path:
    DEF_DIR.mkdir(parents=True, exist_ok=True)
    path = DEF_DIR / name
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def build_finger_key() -> dict:
    """Articulated index finger + single illuminated mechanical key."""
    return {
        "schemaVersion": 1,
        "assetId": "prop.finger-key",
        "assetVersion": "1.0.0",
        "kind": "articulated-assembly",
        "materials": [
            {"id": "obsidian.matte", "color": [0.015, 0.018, 0.024], "metallic": 0.65, "roughness": 0.42},
            {"id": "silhouette.skin", "color": [0.012, 0.014, 0.018], "metallic": 0.12, "roughness": 0.45},
            {"id": "key.shell", "color": [0.02, 0.14, 0.22], "metallic": 0.15, "roughness": 0.2,
             "emission": {"color": [0.04, 0.78, 1.0], "strength": 3.2}},
            {"id": "key.core", "color": [0.1, 0.6, 0.85], "metallic": 0.05, "roughness": 0.15,
             "emission": {"color": [0.22, 0.96, 1.0], "strength": 6.5}},
        ],
        "meshes": [
            {"id": "plinth-mesh", "materialId": "obsidian.matte", "shape": {"kind": "box", "dimensions": [0.55, 0.55, 0.06]}},
            {"id": "well-mesh", "materialId": "obsidian.matte", "shape": {"kind": "box", "dimensions": [0.18, 0.18, 0.04]}},
            {"id": "keycap-mesh", "materialId": "key.shell", "shape": {"kind": "box", "dimensions": [0.11, 0.11, 0.042]}},
            {"id": "key-top-mesh", "materialId": "key.core", "shape": {"kind": "box", "dimensions": [0.085, 0.085, 0.008]}},
            {"id": "hand-root-mesh", "materialId": "silhouette.skin", "shape": {"kind": "cylinder", "radius": 0.068, "height": 0.28, "segments": 24}},
            {"id": "knuckle-mesh", "materialId": "silhouette.skin", "shape": {"kind": "sphere", "radius": 0.032, "segments": 20, "rings": 12}},
            {"id": "knuckle-pip-mesh", "materialId": "silhouette.skin", "shape": {"kind": "sphere", "radius": 0.025, "segments": 20, "rings": 12}},
            {"id": "knuckle-dip-mesh", "materialId": "silhouette.skin", "shape": {"kind": "sphere", "radius": 0.021, "segments": 20, "rings": 12}},
            {"id": "prox-mesh", "materialId": "silhouette.skin", "shape": {"kind": "cylinder", "radius": 0.026, "height": 0.13, "segments": 20}},
            {"id": "mid-mesh", "materialId": "silhouette.skin", "shape": {"kind": "cylinder", "radius": 0.022, "height": 0.09, "segments": 20}},
            {"id": "dist-mesh", "materialId": "silhouette.skin", "shape": {"kind": "cylinder", "radius": 0.019, "height": 0.065, "segments": 20}},
            {"id": "tip-mesh", "materialId": "silhouette.skin", "shape": {"kind": "sphere", "radius": 0.020, "segments": 20, "rings": 12}},
        ],
        "parts": [
            {"id": "base_plinth", "meshId": "plinth-mesh",
             "transform": {"position": {"x": 0, "y": 0, "z": -0.04}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
            {"id": "key_well", "meshId": "well-mesh", "parentId": "base_plinth",
             "transform": {"position": {"x": 0, "y": 0, "z": 0.04}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
            {"id": "keycap", "meshId": "keycap-mesh", "parentId": "key_well",
             "transform": {"position": {"x": 0, "y": 0, "z": 0.032}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
            {"id": "key_led", "meshId": "key-top-mesh", "parentId": "keycap",
             "transform": {"position": {"x": 0, "y": 0, "z": 0.022}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
            {"id": "hand_palm", "meshId": "hand-root-mesh", "parentId": "base_plinth",
             "transform": {"position": {"x": 0.34, "y": 0, "z": 0.27}, "rotationDegrees": {"x": 0, "y": 68, "z": 0}, "scale": 1}},
            {"id": "knuckle_pivot", "meshId": "knuckle-mesh", "parentId": "base_plinth",
             "transform": {"position": {"x": 0.22, "y": 0, "z": 0.21}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
            {"id": "finger_proximal", "meshId": "prox-mesh", "parentId": "knuckle_pivot",
             "transform": {"position": {"x": -0.055, "y": 0, "z": -0.022}, "rotationDegrees": {"x": 0, "y": 68, "z": 0}, "scale": 1}},
            {"id": "joint_pip", "meshId": "knuckle-pip-mesh", "parentId": "knuckle_pivot",
             "transform": {"position": {"x": -0.115, "y": 0, "z": -0.045}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
            {"id": "finger_middle", "meshId": "mid-mesh", "parentId": "joint_pip",
             "transform": {"position": {"x": -0.036, "y": 0, "z": -0.026}, "rotationDegrees": {"x": 0, "y": 54, "z": 0}, "scale": 1}},
            {"id": "joint_dip", "meshId": "knuckle-dip-mesh", "parentId": "joint_pip",
             "transform": {"position": {"x": -0.072, "y": 0, "z": -0.052}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
            {"id": "finger_distal", "meshId": "dist-mesh", "parentId": "joint_dip",
             "transform": {"position": {"x": -0.018, "y": 0, "z": -0.026}, "rotationDegrees": {"x": 0, "y": 35, "z": 0}, "scale": 1}},
            {"id": "finger_tip", "meshId": "tip-mesh", "parentId": "joint_dip",
             "transform": {"position": {"x": -0.033, "y": 0, "z": -0.048}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        ],
        "handles": [
            {"id": "key.press", "kind": "control-target", "partId": "keycap", "space": "local"},
            {"id": "finger.press", "kind": "control-target", "partId": "knuckle_pivot", "space": "local"},
            {"id": "finger.curl", "kind": "control-target", "partId": "joint_pip", "space": "local"},
        ],
        "joints": [
            {"id": "joint-key-press", "type": "prismatic", "parentPartId": "key_well", "childPartId": "keycap",
             "axis": [0, 0, -1], "limits": {"lower": 0.0, "upper": 0.028}, "defaultValue": 0.0, "controlId": "key.press"},
            {"id": "joint-finger-press", "type": "revolute", "parentPartId": "base_plinth", "childPartId": "knuckle_pivot",
             "axis": [0, 1, 0], "limits": {"lower": -0.6, "upper": 0.6}, "defaultValue": 0.0, "controlId": "finger.press"},
            {"id": "joint-finger-curl", "type": "revolute", "parentPartId": "knuckle_pivot", "childPartId": "joint_pip",
             "axis": [0, 1, 0], "limits": {"lower": -0.6, "upper": 0.6}, "defaultValue": 0.0, "controlId": "finger.curl"},
        ],
        "capabilities": {
            "assetClass": "prop",
            "requirements": ["articulation"],
            "mappings": [
                {"capability": "articulation", "handle": "key.press", "space": "local"},
                {"capability": "articulation", "handle": "finger.press", "space": "local"},
            ],
        },
        "provenance": {"source": "filmie-overclocked"},
    }


def build_concentric_eye() -> dict:
    """Multi-layered concentric geometric eye with deep Y-axis parallax and counter-rotating rings."""
    parts = [
        {"id": "hub", "meshId": "hub-mesh",
         "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "ring_outer", "meshId": "hub-mesh", "parentId": "hub",
         "transform": {"position": {"x": 0, "y": 1.1, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "ring_mid", "meshId": "hub-mesh", "parentId": "hub",
         "transform": {"position": {"x": 0, "y": 0.45, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "ring_inner", "meshId": "hub-mesh", "parentId": "hub",
         "transform": {"position": {"x": 0, "y": -0.1, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "reticle", "meshId": "hub-mesh", "parentId": "hub",
         "transform": {"position": {"x": 0, "y": -0.45, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "core_eye", "meshId": "core-mesh", "parentId": "reticle",
         "transform": {"position": {"x": 0, "y": -0.22, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "pupil_black", "meshId": "pupil-mesh", "parentId": "core_eye",
         "transform": {"position": {"x": 0, "y": -0.19, "z": 0}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1}},
    ]

    # Add segmented arcs to ring_outer (16), ring_mid (12), ring_inner (8), reticle (4)
    for i in range(16):
        ang = (2 * math.pi * i) / 16
        r = 1.65
        parts.append({
            "id": f"outer_seg_{i}",
            "meshId": "outer-arc-mesh" if i % 2 == 0 else "outer-strut-mesh",
            "parentId": "ring_outer",
            "transform": {
                "position": {"x": round(r * math.cos(ang), 4), "y": 0, "z": round(r * math.sin(ang), 4)},
                "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 3), "z": 0},
                "scale": 1,
            },
        })
    for i in range(12):
        ang = (2 * math.pi * i) / 12
        r = 1.08
        parts.append({
            "id": f"mid_seg_{i}",
            "meshId": "mid-arc-mesh",
            "parentId": "ring_mid",
            "transform": {
                "position": {"x": round(r * math.cos(ang), 4), "y": 0, "z": round(r * math.sin(ang), 4)},
                "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 3), "z": 0},
                "scale": 1,
            },
        })
    for i in range(8):
        ang = (2 * math.pi * i) / 8
        r = 0.62
        parts.append({
            "id": f"inner_seg_{i}",
            "meshId": "inner-arc-mesh",
            "parentId": "ring_inner",
            "transform": {
                "position": {"x": round(r * math.cos(ang), 4), "y": 0, "z": round(r * math.sin(ang), 4)},
                "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 3), "z": 0},
                "scale": 1,
            },
        })
    for i in range(4):
        ang = (2 * math.pi * i) / 4
        r = 0.32
        parts.append({
            "id": f"reticle_vane_{i}",
            "meshId": "reticle-vane-mesh",
            "parentId": "reticle",
            "transform": {
                "position": {"x": round(r * math.cos(ang), 4), "y": 0, "z": round(r * math.sin(ang), 4)},
                "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 3), "z": 0},
                "scale": 1,
            },
        })

    return {
        "schemaVersion": 1,
        "assetId": "prop.concentric-eye",
        "assetVersion": "1.0.0",
        "kind": "articulated-assembly",
        "materials": [
            {"id": "eye.obsidian", "color": [0.015, 0.02, 0.028], "metallic": 0.85, "roughness": 0.28},
            {"id": "eye.cyan", "color": [0.02, 0.25, 0.35], "metallic": 0.2, "roughness": 0.2,
             "emission": {"color": [0.05, 0.86, 1.0], "strength": 3.8}},
            {"id": "eye.white_cyan", "color": [0.3, 0.8, 0.95], "metallic": 0.1, "roughness": 0.15,
             "emission": {"color": [0.55, 0.96, 1.0], "strength": 5.2}},
            {"id": "eye.void", "color": [0.002, 0.003, 0.005], "metallic": 0.0, "roughness": 0.9},
        ],
        "meshes": [
            {"id": "hub-mesh", "materialId": "eye.obsidian", "shape": {"kind": "box", "dimensions": [0.02, 0.02, 0.02]}},
            {"id": "outer-arc-mesh", "materialId": "eye.obsidian", "shape": {"kind": "box", "dimensions": [0.09, 0.16, 0.42]}},
            {"id": "outer-strut-mesh", "materialId": "eye.cyan", "shape": {"kind": "box", "dimensions": [0.03, 0.08, 0.28]}},
            {"id": "mid-arc-mesh", "materialId": "eye.cyan", "shape": {"kind": "box", "dimensions": [0.035, 0.12, 0.34]}},
            {"id": "inner-arc-mesh", "materialId": "eye.white_cyan", "shape": {"kind": "box", "dimensions": [0.028, 0.08, 0.24]}},
            {"id": "reticle-vane-mesh", "materialId": "eye.white_cyan", "shape": {"kind": "box", "dimensions": [0.16, 0.025, 0.018]}},
            {"id": "core-mesh", "materialId": "eye.cyan", "shape": {"kind": "sphere", "radius": 0.18, "segments": 24, "rings": 16}},
            {"id": "pupil-mesh", "materialId": "eye.void", "shape": {"kind": "cylinder", "radius": 0.085, "height": 0.06, "segments": 24}},
        ],
        "parts": parts,
        "handles": [
            {"id": "ring.outer.spin", "kind": "control-target", "partId": "ring_outer", "space": "local"},
            {"id": "ring.mid.spin", "kind": "control-target", "partId": "ring_mid", "space": "local"},
            {"id": "ring.inner.spin", "kind": "control-target", "partId": "ring_inner", "space": "local"},
            {"id": "reticle.spin", "kind": "control-target", "partId": "reticle", "space": "local"},
            {"id": "core.depth", "kind": "control-target", "partId": "core_eye", "space": "local"},
        ],
        "joints": [
            {"id": "j-outer", "type": "continuous", "parentPartId": "hub", "childPartId": "ring_outer", "axis": [0, 1, 0], "defaultValue": 0, "controlId": "ring.outer.spin"},
            {"id": "j-mid", "type": "continuous", "parentPartId": "hub", "childPartId": "ring_mid", "axis": [0, 1, 0], "defaultValue": 0, "controlId": "ring.mid.spin"},
            {"id": "j-inner", "type": "continuous", "parentPartId": "hub", "childPartId": "ring_inner", "axis": [0, 1, 0], "defaultValue": 0, "controlId": "ring.inner.spin"},
            {"id": "j-reticle", "type": "continuous", "parentPartId": "hub", "childPartId": "reticle", "axis": [0, 1, 0], "defaultValue": 0, "controlId": "reticle.spin"},
            {"id": "j-depth", "type": "prismatic", "parentPartId": "reticle", "childPartId": "core_eye", "axis": [0, -1, 0], "limits": {"lower": -0.6, "upper": 0.6}, "defaultValue": 0, "controlId": "core.depth"},
        ],
        "capabilities": {
            "assetClass": "prop",
            "requirements": ["articulation"],
            "mappings": [{"capability": "articulation", "handle": "ring.outer.spin", "space": "local"}],
        },
        "provenance": {"source": "filmie-overclocked"},
    }


def build_macro_eye() -> dict:
    """Extreme macro unblinking human/mechanical eye with concentric iris reflections & aperture contraction."""
    parts = [
        {"id": "socket_root", "meshId": "tiny-hub",
         "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "eyeball_sclera", "meshId": "sclera-mesh", "parentId": "socket_root",
         "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1}},
        {"id": "iris_backing", "meshId": "iris-back-mesh", "parentId": "socket_root",
         "transform": {"position": {"x": 0, "y": -0.455, "z": 0}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1}},
        {"id": "pupil_void", "meshId": "pupil-core-mesh", "parentId": "socket_root",
         "transform": {"position": {"x": 0, "y": -0.486, "z": 0}, "rotationDegrees": {"x": 90, "y": 0, "z": 0}, "scale": 1}},
    ]

    # Smooth swept curved upper & lower eyelid contours emerging from shadow
    upper_pts = [[-0.58 + 0.145 * i, -0.34 - 0.10 * ((i - 4) / 4.0) ** 2, 0.25 - 0.17 * ((i - 4) / 4.0) ** 2] for i in range(9)]
    lower_pts = [[-0.58 + 0.145 * i, -0.34 - 0.10 * ((i - 4) / 4.0) ** 2, -0.24 + 0.14 * ((i - 4) / 4.0) ** 2] for i in range(9)]
    parts.append({
        "id": "lid_upper_arch",
        "meshId": "lid-upper-sweep",
        "parentId": "socket_root",
        "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
    })
    parts.append({
        "id": "lid_lower_arch",
        "meshId": "lid-lower-sweep",
        "parentId": "socket_root",
        "transform": {"position": {"x": 0, "y": 0, "z": 0}, "rotationDegrees": {"x": 0, "y": 0, "z": 0}, "scale": 1},
    })

    # Concentric glowing reflection ring segments reflected across the cornea/iris
    for ring_idx, (rad, count, mesh_id, y_off) in enumerate([
        (0.185, 20, "reflect-seg-outer", -0.494),
        (0.132, 14, "reflect-seg-mid", -0.496),
        (0.082, 10, "reflect-seg-inner", -0.498),
    ]):
        for i in range(count):
            ang = (2 * math.pi * i) / count
            parts.append({
                "id": f"refl_{ring_idx}_{i}",
                "meshId": mesh_id,
                "parentId": "socket_root",
                "transform": {
                    "position": {"x": round(rad * math.cos(ang), 4), "y": y_off, "z": round(rad * math.sin(ang), 4)},
                    "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 3), "z": 0},
                    "scale": 1,
                },
            })

    # 8 overlapping mechanical camera-aperture blades arranged radially around pupil
    handles = []
    joints = []
    for i in range(8):
        ang = (2 * math.pi * i) / 8
        piv_r = 0.135
        piv_id = f"aperture_pivot_{i}"
        blade_id = f"aperture_blade_{i}"
        parts.append({
            "id": piv_id,
            "meshId": "tiny-hub",
            "parentId": "socket_root",
            "transform": {
                "position": {"x": round(piv_r * math.cos(ang), 4), "y": round(-0.468 - 0.0014 * i, 4), "z": round(piv_r * math.sin(ang), 4)},
                "rotationDegrees": {"x": 0, "y": round(-math.degrees(ang), 3), "z": 0},
                "scale": 1,
            },
        })
        parts.append({
            "id": blade_id,
            "meshId": "aperture-blade-mesh",
            "parentId": piv_id,
            "transform": {
                "position": {"x": -0.025, "y": 0.0, "z": 0.048},
                "rotationDegrees": {"x": 0, "y": -28, "z": 0},
                "scale": 1,
            },
        })
        ctrl_id = f"aperture.{i}"
        handles.append({"id": ctrl_id, "kind": "control-target", "partId": piv_id, "space": "local"})
        joints.append({
            "id": f"joint-aperture-{i}",
            "type": "revolute",
            "parentPartId": "socket_root",
            "childPartId": piv_id,
            "axis": [0, 1, 0],
            "limits": {"lower": -0.9, "upper": 0.9},
            "defaultValue": 0.0,
            "controlId": ctrl_id,
        })

    return {
        "schemaVersion": 1,
        "assetId": "prop.macro-eye",
        "assetVersion": "1.0.0",
        "kind": "articulated-assembly",
        "materials": [
            {"id": "sclera.obsidian", "color": [0.02, 0.028, 0.04], "metallic": 0.25, "roughness": 0.14},
            {"id": "lid.silhouette", "color": [0.015, 0.018, 0.025], "metallic": 0.55, "roughness": 0.35},
            {"id": "iris.cyan", "color": [0.02, 0.18, 0.28], "metallic": 0.45, "roughness": 0.18,
             "emission": {"color": [0.03, 0.45, 0.72], "strength": 1.1}},
            {"id": "blade.obsidian", "color": [0.018, 0.024, 0.032], "metallic": 0.82, "roughness": 0.28},
            {"id": "reflect.cyan", "color": [0.2, 0.85, 1.0], "metallic": 0.1, "roughness": 0.12,
             "emission": {"color": [0.18, 0.92, 1.0], "strength": 4.2}},
            {"id": "pupil.black", "color": [0.001, 0.001, 0.002], "metallic": 0.0, "roughness": 0.95},
        ],
        "meshes": [
            {"id": "tiny-hub", "materialId": "pupil.black", "shape": {"kind": "box", "dimensions": [0.006, 0.006, 0.006]}},
            {"id": "sclera-mesh", "materialId": "sclera.obsidian", "shape": {"kind": "sphere", "radius": 0.45, "segments": 32, "rings": 20}},
            {"id": "iris-back-mesh", "materialId": "iris.cyan", "shape": {"kind": "cylinder", "radius": 0.22, "height": 0.010, "segments": 32}},
            {"id": "pupil-core-mesh", "materialId": "pupil.black", "shape": {"kind": "cylinder", "radius": 0.045, "height": 0.010, "segments": 24}},
            {"id": "lid-upper-sweep", "materialId": "lid.silhouette", "shape": {
                "kind": "sweep",
                "path": {"kind": "polyline", "points": [[round(c, 4) for c in p] for p in upper_pts]},
                "profile": [[-0.08, -0.05], [0.14, -0.05], [0.14, 0.09], [-0.08, 0.09]],
                "up": [0, 0, 1],
            }},
            {"id": "lid-lower-sweep", "materialId": "lid.silhouette", "shape": {
                "kind": "sweep",
                "path": {"kind": "polyline", "points": [[round(c, 4) for c in p] for p in lower_pts]},
                "profile": [[-0.08, -0.08], [0.14, -0.08], [0.14, 0.05], [-0.08, 0.05]],
                "up": [0, 0, 1],
            }},
            {"id": "aperture-blade-mesh", "materialId": "blade.obsidian", "shape": {"kind": "box", "dimensions": [0.095, 0.005, 0.125]}},
            {"id": "reflect-seg-outer", "materialId": "reflect.cyan", "shape": {"kind": "box", "dimensions": [0.007, 0.006, 0.068]}},
            {"id": "reflect-seg-mid", "materialId": "reflect.cyan", "shape": {"kind": "box", "dimensions": [0.007, 0.006, 0.058]}},
            {"id": "reflect-seg-inner", "materialId": "reflect.cyan", "shape": {"kind": "box", "dimensions": [0.006, 0.006, 0.048]}},
        ],
        "parts": parts,
        "handles": handles,
        "joints": joints,
        "capabilities": {
            "assetClass": "prop",
            "requirements": ["articulation"],
            "mappings": [{"capability": "articulation", "handle": "aperture.0", "space": "local"}],
        },
        "provenance": {"source": "filmie-overclocked"},
    }


if __name__ == "__main__":
    write_def("finger-key.definition.json", build_finger_key())
    write_def("concentric-eye.definition.json", build_concentric_eye())
    write_def("macro-eye.definition.json", build_macro_eye())
    print("Wrote procedural definitions to", DEF_DIR)
