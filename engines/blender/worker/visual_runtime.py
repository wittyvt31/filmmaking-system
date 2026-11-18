"""Translate Filmie's visual profiles and surface definitions into Blender nodes."""
import math

import bpy

from animation_curves import action_fcurves, sample_track


def image_asset(asset, data=False):
    image = bpy.data.images.load(asset["localPath"], check_existing=False)
    if data:
        image.colorspace_settings.name = "Non-Color"
    image.pack()
    return image


def source(tree, socket, destination):
    if socket.is_linked:
        tree.links.new(socket.links[0].from_socket, destination)
    else:
        destination.default_value = socket.default_value


def build_material(spec):
    material = bpy.data.materials.new(spec["id"])
    material["filmie_surface"] = True
    material["filmie_material_id"] = spec["id"]
    color = (*spec["color"], 1.0)
    material.diffuse_color = (*spec["color"], spec.get("opacity", 1.0))
    material.roughness = spec["roughness"]
    material.metallic = spec["metallic"]
    material.use_nodes = True
    tree = material.node_tree
    shader = tree.nodes.get("Principled BSDF")
    for socket, value in {
        "Base Color": color,
        "Roughness": spec["roughness"],
        "Metallic": spec["metallic"],
        "Alpha": spec.get("opacity", 1.0),
        "IOR": spec.get("ior", 1.5),
        "Transmission Weight": spec.get("transmission", 0.0),
    }.items():
        shader.inputs[socket].default_value = value
    if spec.get("transmission", 0):
        material.use_raytrace_refraction = True
    if "emission" in spec:
        shader.inputs["Emission Color"].default_value = (*spec["emission"]["color"], 1.0)
        shader.inputs["Emission Strength"].default_value = spec["emission"]["strength"]
    base_node = None
    if "colorKeys" in spec:
        base_node = tree.nodes.new("ShaderNodeRGB")
        base_node.name = "Filmie Base Color"
        base_node.outputs[0].default_value = color
        tree.links.new(base_node.outputs[0], shader.inputs["Base Color"])
    alpha_node = None
    if "opacityKeys" in spec:
        alpha_node = tree.nodes.new("ShaderNodeValue")
        alpha_node.name = "Filmie Opacity"
        alpha_node.outputs[0].default_value = spec.get("opacity", 1.0)
        tree.links.new(alpha_node.outputs[0], shader.inputs["Alpha"])
    fresnel = spec.get("fresnelFade")
    if (fresnel or "opacityKeys" in spec or spec.get("opacity", 1.0) < 1.0) and hasattr(material, "surface_render_method"):
        material.surface_render_method = "BLENDED"
    if fresnel:
        layer_weight = tree.nodes.new("ShaderNodeLayerWeight")
        layer_weight.inputs["Blend"].default_value = float(fresnel.get("blend", 0.5))
        invert = tree.nodes.new("ShaderNodeMath")
        invert.operation = "SUBTRACT"
        invert.inputs[0].default_value = 1.0
        tree.links.new(layer_weight.outputs["Facing"], invert.inputs[1])
        power = tree.nodes.new("ShaderNodeMath")
        power.operation = "POWER"
        power.use_clamp = True
        power.inputs[1].default_value = float(fresnel.get("power", 2.0))
        tree.links.new(invert.outputs[0], power.inputs[0])
        fade_mul = tree.nodes.new("ShaderNodeMath")
        fade_mul.operation = "MULTIPLY"
        fade_mul.use_clamp = True
        if alpha_node is not None:
            tree.links.new(alpha_node.outputs[0], fade_mul.inputs[0])
        else:
            fade_mul.inputs[0].default_value = float(spec.get("opacity", 1.0))
        tree.links.new(power.outputs[0], fade_mul.inputs[1])
        tree.links.new(fade_mul.outputs[0], shader.inputs["Alpha"])
    if "emissionKeys" in spec:
        emit_color = tree.nodes.new("ShaderNodeRGB")
        emit_color.name = "Filmie Emission Color"
        emit_color.outputs[0].default_value = (
            (*spec["emission"]["color"], 1.0) if "emission" in spec else (0.0, 0.0, 0.0, 1.0)
        )
        tree.links.new(emit_color.outputs[0], shader.inputs["Emission Color"])
        emit_strength = tree.nodes.new("ShaderNodeValue")
        emit_strength.name = "Filmie Emission Strength"
        emit_strength.outputs[0].default_value = (
            spec["emission"]["strength"] if "emission" in spec else 0.0
        )
        tree.links.new(emit_strength.outputs[0], shader.inputs["Emission Strength"])
    procedural = spec.get("procedural")
    if procedural:
        kind = procedural["kind"]
        pattern = tree.nodes.new("ShaderNodeTexNoise" if kind == "noise" else "ShaderNodeTexChecker")
        coordinates = tree.nodes.new("ShaderNodeTexCoord")
        tree.links.new(coordinates.outputs["Generated"], pattern.inputs["Vector"])
        pattern.inputs["Scale"].default_value = procedural["scale"]
        palette = tree.nodes.new("ShaderNodeMixRGB")
        if base_node is not None:
            tree.links.new(base_node.outputs[0], palette.inputs[1])
        else:
            palette.inputs[1].default_value = color
        palette.inputs[2].default_value = (*procedural["color"], 1.0)
        tree.links.new(pattern.outputs["Fac"], palette.inputs[0])
        tree.links.new(palette.outputs[0], shader.inputs["Base Color"])
    for slot, texture in spec.get("textures", {}).items():
        sampler = tree.nodes.new("ShaderNodeTexImage")
        sampler.image = image_asset(texture["asset"], data=slot != "color")
        sampler.projection = "BOX"
        sampler.projection_blend = 0.15
        coords = tree.nodes.new("ShaderNodeTexCoord")
        vector = tree.nodes.new("ShaderNodeVectorMath")
        vector.operation = "SCALE"
        vector.inputs["Scale"].default_value = texture.get("scale", 1.0)
        tree.links.new(coords.outputs["Generated"], vector.inputs[0])
        tree.links.new(vector.outputs[0], sampler.inputs["Vector"])
        if slot == "color":
            destination = shader.inputs["Base Color"]
            tint = tree.nodes.new("ShaderNodeMixRGB")
            tint.blend_type = "MULTIPLY"
            tint.inputs[0].default_value = 1
            source(tree, destination, tint.inputs[1])
            tree.links.new(sampler.outputs["Color"], tint.inputs[2])
            tree.links.new(tint.outputs[0], destination)
        elif slot == "opacity":
            alpha = tree.nodes.new("ShaderNodeMath")
            alpha.operation = "MULTIPLY"
            if alpha_node is not None:
                tree.links.new(alpha_node.outputs[0], alpha.inputs[1])
            else:
                alpha.inputs[1].default_value = spec.get("opacity", 1.0)
            tree.links.new(sampler.outputs["Color"], alpha.inputs[0])
            tree.links.new(alpha.outputs[0], shader.inputs["Alpha"])
        else:
            tree.links.new(sampler.outputs["Color"], shader.inputs[slot.title()])
    return material


def animate_materials(materials_spec, duration_frames):
    by_id = {
        mat.get("filmie_material_id"): mat
        for mat in bpy.data.materials
        if mat.get("filmie_surface") and mat.get("filmie_material_id")
    }
    mix_scalar = lambda a, b, t: a + (b - a) * t
    mix_vec = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
    for spec in materials_spec:
        has_keys = any(field in spec for field in ("colorKeys", "opacityKeys", "emissionKeys"))
        if not has_keys:
            continue
        material = by_id.get(spec["id"])
        if material is None or not material.node_tree:
            continue
        tree = material.node_tree
        tree.animation_data_clear()
        nodes = tree.nodes
        base_node = nodes.get("Filmie Base Color")
        alpha_node = nodes.get("Filmie Opacity")
        emit_color = nodes.get("Filmie Emission Color")
        emit_strength = nodes.get("Filmie Emission Strength")
        for f in range(int(duration_frames)):
            frame = f + 1
            if "colorKeys" in spec and base_node is not None:
                rgb = sample_track(spec["colorKeys"], f, lambda k: k["value"], mix_vec)
                base_node.outputs[0].default_value = (*rgb, 1.0)
                base_node.outputs[0].keyframe_insert(data_path="default_value", frame=frame)
            if "opacityKeys" in spec and alpha_node is not None:
                alpha_node.outputs[0].default_value = sample_track(
                    spec["opacityKeys"], f, lambda k: float(k["value"]), mix_scalar
                )
                alpha_node.outputs[0].keyframe_insert(data_path="default_value", frame=frame)
            if "emissionKeys" in spec and emit_color is not None and emit_strength is not None:
                rgb = sample_track(spec["emissionKeys"], f, lambda k: k["color"], mix_vec)
                strength = sample_track(
                    spec["emissionKeys"], f, lambda k: float(k["strength"]), mix_scalar
                )
                emit_color.outputs[0].default_value = (*rgb, 1.0)
                emit_color.outputs[0].keyframe_insert(data_path="default_value", frame=frame)
                emit_strength.outputs[0].default_value = strength
                emit_strength.outputs[0].keyframe_insert(data_path="default_value", frame=frame)
        if tree.animation_data and tree.animation_data.action:
            for curve in action_fcurves(tree.animation_data.action):
                for point in curve.keyframe_points:
                    point.interpolation = "LINEAR"


def apply_material_style(scene, shading, settings):
    if shading not in {"stylized", "cel"}:
        return
    materials = {slot.material for obj in scene.objects for slot in obj.material_slots
                 if slot.material and slot.material.get("filmie_surface")}
    for material in sorted(materials, key=lambda item: item.name):
        tree = material.node_tree
        pbr = tree.nodes.get("Principled BSDF")
        base = pbr.inputs["Base Color"]
        if shading == "stylized":
            tone = tree.nodes.new("ShaderNodeHueSaturation")
            tone.inputs["Saturation"].default_value = settings.get("saturation", 1.45)
            source(tree, base, tone.inputs["Color"])
            tree.links.new(tone.outputs["Color"], base)
            roughness = tree.nodes.new("ShaderNodeMath")
            roughness.operation = "MULTIPLY"
            roughness.use_clamp = True
            roughness.inputs[1].default_value = settings.get("roughnessScale", 0.7)
            source(tree, pbr.inputs["Roughness"], roughness.inputs[0])
            tree.links.new(roughness.outputs[0], pbr.inputs["Roughness"])
            continue
        diffuse = tree.nodes.new("ShaderNodeBsdfDiffuse")
        diffuse.inputs["Color"].default_value = (1, 1, 1, 1)
        light = tree.nodes.new("ShaderNodeShaderToRGB")
        tree.links.new(diffuse.outputs[0], light.inputs[0])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        bands = settings.get("celBands", 3)
        for i in range(bands):
            position = i * 0.7 / (bands - 1)
            element = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new(position)
            element.position = position
            level = 0.24 + 0.76 * i / (bands - 1)
            element.color = (level, level, level, 1)
        tree.links.new(light.outputs[0], ramp.inputs[0])
        tint = tree.nodes.new("ShaderNodeMixRGB")
        tint.blend_type = "MULTIPLY"
        tint.inputs[0].default_value = 1
        source(tree, base, tint.inputs[1])
        tree.links.new(ramp.outputs[0], tint.inputs[2])
        emission = tree.nodes.new("ShaderNodeEmission")
        tree.links.new(tint.outputs[0], emission.inputs["Color"])
        glow = tree.nodes.new("ShaderNodeEmission")
        source(tree, pbr.inputs["Emission Color"], glow.inputs["Color"])
        source(tree, pbr.inputs["Emission Strength"], glow.inputs["Strength"])
        surface = tree.nodes.new("ShaderNodeAddShader")
        tree.links.new(emission.outputs[0], surface.inputs[0])
        tree.links.new(glow.outputs[0], surface.inputs[1])
        opacity = tree.nodes.new("ShaderNodeMixShader")
        source(tree, pbr.inputs["Alpha"], opacity.inputs[0])
        transparent = tree.nodes.new("ShaderNodeBsdfTransparent")
        tree.links.new(transparent.outputs[0], opacity.inputs[1])
        tree.links.new(surface.outputs[0], opacity.inputs[2])
        tree.links.new(opacity.outputs[0], tree.nodes.get("Material Output").inputs["Surface"])


def configure_environment(scene, shading, settings):
    charcoal = shading == "charcoal"
    scene.view_settings.view_transform = "AgX" if shading == "physical" else "Standard"
    scene.view_settings.look = "Medium High Contrast" if charcoal else "None"
    scene.view_settings.exposure = settings.get("exposure", 0.25 if charcoal else 0)
    scene.view_settings.gamma = 1
    scene.world = bpy.data.worlds.new("Filmie Environment")
    environment = settings.get("environment")
    if charcoal and not environment:
        scene.world.color = (0.045, 0.04, 0.035)
        return
    environment = environment or {"kind": "color", "color": (0.24, 0.28, 0.35), "strength": 0.4}
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    background = tree.nodes.get("Background")
    background.inputs["Strength"].default_value = environment["strength"]
    if environment["kind"] == "color":
        background.inputs["Color"].default_value = (*environment["color"], 1)
    else:
        sampler = tree.nodes.new("ShaderNodeTexEnvironment")
        sampler.image = image_asset(environment["asset"])
        coords = tree.nodes.new("ShaderNodeTexCoord")
        rotation = tree.nodes.new("ShaderNodeVectorRotate")
        rotation.rotation_type = "Z_AXIS"
        rotation.inputs["Angle"].default_value = -math.radians(environment.get("rotationDegrees", 0))
        tree.links.new(coords.outputs["Generated"], rotation.inputs["Vector"])
        tree.links.new(rotation.outputs[0], sampler.inputs["Vector"])
        tree.links.new(sampler.outputs["Color"], background.inputs["Color"])
