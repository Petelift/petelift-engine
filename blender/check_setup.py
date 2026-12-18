"""Prints Blender version and the GPU devices Cycles can use (HIP for AMD)."""
import bpy, sys
print("BLENDER", bpy.app.version_string)
prefs = bpy.context.preferences.addons["cycles"].preferences
for backend in ("HIP", "OPTIX", "CUDA", "ONEAPI", "METAL"):
    try:
        prefs.compute_device_type = backend
        prefs.get_devices()
        devs = [d.name for d in prefs.devices if d.type == backend]
        if devs:
            print("GPU", backend, devs)
    except Exception as e:
        pass
print("EEVEE", "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] or "BLENDER_EEVEE")
