def action_fcurves(action):
    """Return FCurves for a Blender 5.x layered action, with a legacy fallback."""
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    curves = []
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for channel_bag in getattr(strip, "channelbags", []):
                curves.extend(getattr(channel_bag, "fcurves", []))
    return curves


def motion_blend(keyframe, progress):
    interpolation = keyframe.get("interpolation", "linear")
    if interpolation == "linear":
        return progress
    if interpolation == "hold":
        return 0.0
    if interpolation == "ease-in":
        return progress * progress
    if interpolation == "ease-out":
        return 1.0 - (1.0 - progress) ** 2
    if interpolation in ("ease", "ease-in-out"):
        return progress * progress * (3.0 - 2.0 * progress)
    if interpolation == "cubic-bezier":
        x1, y1, x2, y2 = keyframe.get("bezier", (0.42, 0.0, 0.58, 1.0))

        def coordinate(t, first, second):
            return 3 * (1 - t) ** 2 * t * first + 3 * (1 - t) * t ** 2 * second + t ** 3

        low, high = 0.0, 1.0
        for _ in range(24):
            mid = (low + high) / 2
            if coordinate(mid, x1, x2) < progress:
                low = mid
            else:
                high = mid
        return coordinate((low + high) / 2, y1, y2)
    raise RuntimeError("Unsupported motion interpolation: " + interpolation)


def sample_track(keys, frame, value_fn, mix_fn):
    if len(keys) == 1 or frame <= int(keys[0]["frame"]):
        return value_fn(keys[0])
    for index in range(len(keys) - 1):
        left = keys[index]
        right = keys[index + 1]
        left_frame = int(left["frame"])
        right_frame = int(right["frame"])
        if frame <= right_frame:
            span = max(1, right_frame - left_frame)
            blend = motion_blend(left, (frame - left_frame) / span)
            return mix_fn(value_fn(left), value_fn(right), blend)
    return value_fn(keys[-1])
