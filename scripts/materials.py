"""
Materials: outer and inside looks for objects, plus the fixed lab materials
(wood board, steel blade).

A recipe describes a material like this:
    {"color": [0.95, 0.55, 0.70], "roughness": 0.18, "coat": 1.0,
     "subsurface": 0.0, "sparkle": 0.0}
Colours are red, green, blue from 0 to 1.
"""

import bpy


def _bsdf(mat):
    return mat.node_tree.nodes.get("Principled BSDF")


def simple(name, color, roughness, metallic=0.0, coat=0.0):
    """A plain material: one colour, how rough or shiny, optional clear coat."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = _bsdf(mat)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Coat Weight"].default_value = coat
    return mat


def from_recipe(name, spec):
    """Builds a material from a recipe entry (see the top of this file)."""
    mat = simple(name, spec["color"], spec.get("roughness", 0.3),
                 spec.get("metallic", 0.0), spec.get("coat", 0.0))
    nt = mat.node_tree
    b = _bsdf(mat)
    if spec.get("subsurface", 0) > 0:          # soft, slightly see-through look (soap, fruit)
        b.inputs["Subsurface Weight"].default_value = spec["subsurface"]
        b.inputs["Subsurface Radius"].default_value = (0.01, 0.006, 0.004)
        b.inputs["Subsurface Scale"].default_value = 0.2
    if spec.get("sparkle", 0) > 0:             # tiny glittering flecks (for inside reveals)
        noise = nt.nodes.new("ShaderNodeTexVoronoi")
        noise.inputs["Scale"].default_value = 900.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[1].position = 0.08 * spec["sparkle"]
        ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
        ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
        nt.links.new(noise.outputs["Distance"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Metallic"])
    return mat


def wood():
    """Warm procedural wood grain for the chopping board."""
    mat = simple("BoardWood", (0.5, 0.32, 0.17), 0.5)
    nt = mat.node_tree
    b = _bsdf(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.0, 14.0, 1.0)   # stretch grain along the board
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 4.0
    wave.inputs["Distortion"].default_value = 4.0
    wave.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.36, 0.21, 0.10, 1)
    ramp.color_ramp.elements[1].color = (0.58, 0.38, 0.21, 1)
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return mat


def steel():
    return simple("BladeSteel", (0.85, 0.86, 0.88), 0.18, metallic=1.0)


def apply_outer_and_inside(obj, outer_spec, inside_spec):
    """Slot 0 = outside of the object, slot 1 = the inside shown on cut faces."""
    obj.data.materials.clear()
    obj.data.materials.append(from_recipe(obj.name + "_Outer", outer_spec))
    obj.data.materials.append(from_recipe(obj.name + "_Inside", inside_spec))
