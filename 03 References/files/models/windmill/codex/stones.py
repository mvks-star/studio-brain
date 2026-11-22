import bpy
import bmesh
import math
import random

random.seed(7)

RF = 4.158
HALF_FACE = RF * math.tan(math.radians(22.5))
Z_TOP = 1.25
JOINT_MIN = 0.09
JOINT_MAX = 0.13
BACK_RADIUS = RF - 0.25
DOOR_EDGE = 1.45


def linear_channel(value):
    value = value / 255.0
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def get_material(name, color, roughness):
    material = bpy.data.materials.get(name)
    if material is None:
        material = bpy.data.materials.new(name)
    material.use_nodes = True
    rgba = tuple(linear_channel(channel) for channel in color) + (1.0,)
    material.diffuse_color = rgba
    principled = material.node_tree.nodes.get("Principled BSDF")
    if principled is not None:
        principled.inputs["Base Color"].default_value = rgba
        principled.inputs["Roughness"].default_value = roughness
    return material


def partition(start, end, count):
    weights = [random.uniform(0.9, 1.1) for _ in range(count)]
    total = sum(weights)
    values = [start]
    for weight in weights[:-1]:
        values.append(values[-1] + (end - start) * weight / total)
    values.append(end)
    return values


def stagger_cuts(cuts, start, end):
    average = (end - start) / (len(cuts) - 1)
    shift = random.choice((-1.0, 1.0)) * random.uniform(0.38, 0.52) * average
    result = [start]
    for index, value in enumerate(cuts[1:-1], 1):
        candidate = value + shift + random.uniform(-0.06, 0.06)
        lower = result[-1] + 0.48
        upper = end - (len(cuts) - index - 1) * 0.48
        result.append(max(lower, min(upper, candidate)))
    result.append(end)
    return result


def boundary_function(cuts, values):
    def sample(u):
        if u <= cuts[0]:
            return values[0]
        if u >= cuts[-1]:
            return values[-1]
        for index in range(len(cuts) - 1):
            if cuts[index] <= u <= cuts[index + 1]:
                factor = (u - cuts[index]) / (cuts[index + 1] - cuts[index])
                return values[index] + (values[index + 1] - values[index]) * factor
        return values[-1]
    return sample


def move_toward(first, second, distance):
    length = math.hypot(second[0] - first[0], second[1] - first[1])
    if length <= distance:
        return second
    factor = distance / length
    return (first[0] + (second[0] - first[0]) * factor, first[1] + (second[1] - first[1]) * factor)


def chamfer_outline(points, corner_indices):
    result = []
    corner_set = set(corner_indices)
    for index, point in enumerate(points):
        if index not in corner_set:
            result.append(point)
            continue
        previous = points[(index - 1) % len(points)]
        following = points[(index + 1) % len(points)]
        cut = random.uniform(0.06, 0.12)
        incoming = move_toward(point, previous, min(cut, math.hypot(point[0] - previous[0], point[1] - previous[1]) * 0.32))
        outgoing = move_toward(point, following, min(cut, math.hypot(point[0] - following[0], point[1] - following[1]) * 0.32))
        result.extend((incoming, outgoing))
    return result


def make_outline(row, cuts, gaps, boundary, index):
    left_cut = cuts[index]
    right_cut = cuts[index + 1]
    left_base = left_cut + gaps[index] * 0.5
    right_base = right_cut - gaps[index + 1] * 0.5
    slant = min(0.15, max(0.02, (right_base - left_base) * 0.22))
    left_bottom = left_base + random.uniform(-slant, slant)
    right_bottom = right_base + random.uniform(-slant, slant)
    left_top = left_base + random.uniform(-slant, slant)
    right_top = right_base + random.uniform(-slant, slant)
    if left_bottom >= right_bottom - 0.22:
        left_bottom = left_base - slant * 0.5
        right_bottom = right_base + slant * 0.5
    if left_top >= right_top - 0.22:
        left_top = left_base - slant * 0.5
        right_top = right_base + slant * 0.5
    if row == 0:
        bottom_left = (left_bottom, 0.0)
        bottom_right = (right_bottom, 0.0)
        top_left = (left_top, boundary(left_top))
        top_right = (right_top, boundary(right_top))
        top_mid_u = (top_left[0] + top_right[0]) * 0.5
        top_mid = (top_mid_u, boundary(top_mid_u) + random.uniform(0.02, 0.05))
        points = [bottom_left, bottom_right, top_right, top_mid, top_left]
        corners = (0, 1, 2, 4)
    else:
        bottom_left = (left_bottom, boundary(left_bottom))
        bottom_right = (right_bottom, boundary(right_bottom))
        bottom_mid_u = (bottom_left[0] + bottom_right[0]) * 0.5
        bottom_mid = (bottom_mid_u, boundary(bottom_mid_u) - random.uniform(0.02, 0.05))
        top_left = (left_top, Z_TOP)
        top_right = (right_top, Z_TOP)
        points = [bottom_left, bottom_mid, bottom_right, top_right, top_left]
        corners = (0, 2, 3, 4)
    return chamfer_outline(points, corners)


def to_world(face_index, radius, u, z):
    angle = math.radians(45.0 * face_index)
    normal = (math.cos(angle), math.sin(angle), 0.0)
    tangent = (-math.sin(angle), math.cos(angle), 0.0)
    return (normal[0] * radius + tangent[0] * u, normal[1] * radius + tangent[1] * u, z)


def finish_mesh(mesh, name, material):
    mesh.materials.append(material)
    mesh.update(calc_edges=True)
    mesh.calc_loop_triangles()
    for polygon in mesh.polygons:
        polygon.use_smooth = False
        polygon.material_index = 0
    object_value = bpy.data.objects.new(name, mesh)
    windmill.objects.link(object_value)
    return len(mesh.loop_triangles)


def create_stone(name, face_index, outline, depth, material):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    back_vertices = [bm.verts.new(to_world(face_index, BACK_RADIUS, u, z)) for u, z in outline]
    front_vertices = [bm.verts.new(to_world(face_index, RF + depth, u, z)) for u, z in outline]
    bm.verts.ensure_lookup_table()
    bm.faces.new(tuple(reversed(back_vertices)))
    front_face = bm.faces.new(tuple(front_vertices))
    for index in range(len(outline)):
        bm.faces.new((back_vertices[index], back_vertices[(index + 1) % len(outline)], front_vertices[(index + 1) % len(outline)], front_vertices[index]))
    bmesh.ops.bevel(bm, geom=list(front_face.edges), offset=0.05, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    return finish_mesh(mesh, name, material)


def create_corner_stone(name, face_index, row, width_first, width_second, left_boundary, right_boundary, corner_level, depth, material):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    start_u = HALF_FACE - width_first
    end_u = -HALF_FACE + width_second
    start_level = left_boundary(start_u)
    end_level = right_boundary(end_u)
    midpoint_left = (start_u + HALF_FACE) * 0.5
    midpoint_right = (-HALF_FACE + end_u) * 0.5
    if row == 0:
        left_bottom = (start_u + random.uniform(-0.035, 0.035), 0.0)
        left_top = (start_u - random.uniform(-0.035, 0.035), start_level)
        right_bottom = (end_u + random.uniform(-0.035, 0.035), 0.0)
        right_top = (end_u - random.uniform(-0.035, 0.035), end_level)
        left_mid_top = (midpoint_left, left_boundary(midpoint_left) + random.uniform(0.02, 0.05))
        right_mid_bottom = (midpoint_right, 0.0)
    else:
        left_bottom = (start_u + random.uniform(-0.035, 0.035), start_level)
        left_top = (start_u - random.uniform(-0.035, 0.035), Z_TOP)
        right_bottom = (end_u + random.uniform(-0.035, 0.035), end_level)
        right_top = (end_u - random.uniform(-0.035, 0.035), Z_TOP)
        left_mid_top = (midpoint_left, Z_TOP)
        right_mid_bottom = (midpoint_right, right_boundary(midpoint_right) - random.uniform(0.02, 0.05))

    keys = {
        "a": (face_index, left_bottom[0], left_bottom[1]),
        "b": (face_index, HALF_FACE, 0.0 if row == 0 else corner_level),
        "c": (face_index, HALF_FACE, corner_level if row == 0 else Z_TOP),
        "d": (face_index, left_mid_top[0], left_mid_top[1]),
        "e": (face_index, left_top[0], left_top[1]),
        "g": ((face_index + 1) % 8, right_mid_bottom[0], right_mid_bottom[1]),
        "h": ((face_index + 1) % 8, right_bottom[0], right_bottom[1]),
        "i": ((face_index + 1) % 8, right_top[0], right_top[1]),
    }
    front = {}
    back = {}
    for key, (face, u, z) in keys.items():
        front[key] = bm.verts.new(to_world(face, RF + depth, u, z))
        back[key] = bm.verts.new(to_world(face, BACK_RADIUS, u, z))
    front_left = bm.faces.new((front["a"], front["b"], front["c"], front["d"], front["e"]))
    front_right = bm.faces.new((front["b"], front["g"], front["h"], front["i"], front["c"]))
    bm.faces.new(tuple(reversed((back["a"], back["b"], back["c"], back["d"], back["e"]))))
    bm.faces.new(tuple(reversed((back["b"], back["g"], back["h"], back["i"], back["c"]))))
    front_edges = [edge for face in (front_left, front_right) for edge in face.edges if len(edge.link_faces) == 1]
    outer_edges = (("a", "b"), ("c", "d"), ("d", "e"), ("e", "a"), ("b", "g"), ("g", "h"), ("h", "i"), ("i", "c"))
    for first, second in outer_edges:
        bm.faces.new((back[first], back[second], front[second], front[first]))
    bmesh.ops.bevel(bm, geom=front_edges, offset=0.05, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    return finish_mesh(mesh, name, material)


for object_value in list(bpy.data.objects):
    if object_value.name.startswith("Stone_"):
        bpy.data.objects.remove(object_value, do_unlink=True)

windmill = bpy.data.collections.get("Windmill")
if windmill is None:
    windmill = bpy.data.collections.new("Windmill")
    bpy.context.scene.collection.children.link(windmill)

stone_a = get_material("StoneA", (109, 102, 92), 0.88)
stone_b = get_material("StoneB", (143, 134, 123), 0.86)
stone_c = get_material("StoneC", (164, 155, 142), 0.84)
mortar = get_material("Mortar", (176, 167, 152), 0.94)
stone_materials = (stone_a, stone_b, stone_c)
stone_weights = (0.36, 0.40, 0.24)

foundation = bpy.data.objects.get("Foundation")
if foundation is not None:
    foundation.scale.x = 0.9 * (RF + 0.05) / RF
    foundation.scale.y = 0.9 * (RF + 0.05) / RF
    foundation.scale.z = 1.0
    if hasattr(foundation.data, "materials"):
        foundation.data.materials.clear()
        foundation.data.materials.append(mortar)
        for polygon in foundation.data.polygons:
            polygon.material_index = 0

corner_levels = [0.625 + random.uniform(-0.08, 0.08) for _ in range(8)]
corner_widths = []
door_width = HALF_FACE - DOOR_EDGE
for corner_index in range(8):
    first_max = 0.45
    second_max = 0.45
    if corner_index == 6:
        first_max = min(first_max, door_width - 0.01)
    if (corner_index + 1) % 8 == 6:
        second_max = min(second_max, door_width - 0.01)
    width_first = random.uniform(0.25, first_max)
    width_second = random.uniform(0.25, second_max)
    corner_widths.append((width_first, width_second))

face_boundaries = []
for face_index in range(8):
    cuts = [-HALF_FACE, -HALF_FACE * 0.52, HALF_FACE * 0.03, HALF_FACE * 0.54, HALF_FACE]
    values = [corner_levels[(face_index - 1) % 8], random.uniform(0.55, 0.70), random.uniform(0.55, 0.70), random.uniform(0.55, 0.70), corner_levels[face_index]]
    face_boundaries.append(boundary_function(cuts, values))

count = 0
tris = 0

for face_index in range(8):
    left_width = corner_widths[(face_index - 1) % 8][1]
    right_width = corner_widths[face_index][0]
    left_corner_end = -HALF_FACE + left_width
    right_corner_start = HALF_FACE - right_width
    left_joint = random.uniform(JOINT_MIN, JOINT_MAX)
    right_joint = random.uniform(JOINT_MIN, JOINT_MAX)
    boundary = face_boundaries[face_index]
    if face_index == 6:
        segments = ((left_corner_end, -DOOR_EDGE), (DOOR_EDGE, right_corner_start))
        for segment_index, (start, end) in enumerate(segments):
            if end - start < 0.50:
                continue
            cuts = [start, end]
            gaps = [random.uniform(JOINT_MIN, JOINT_MAX), random.uniform(JOINT_MIN, JOINT_MAX)]
            for row in range(2):
                outline = make_outline(row, cuts, gaps, boundary, 0)
                name = f"Stone_{face_index}_{row}_{segment_index}"
                material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
                tris += create_stone(name, face_index, outline, random.uniform(0.10, 0.15), material)
                count += 1
        continue
    regular_start = left_corner_end + left_joint * 0.5
    regular_end = right_corner_start - right_joint * 0.5
    bottom_cuts = partition(regular_start, regular_end, 4)
    top_cuts = stagger_cuts(bottom_cuts, regular_start, regular_end)
    bottom_gaps = [left_joint] + [random.uniform(JOINT_MIN, JOINT_MAX) for _ in range(3)] + [right_joint]
    top_gaps = [left_joint] + [random.uniform(JOINT_MIN, JOINT_MAX) for _ in range(3)] + [right_joint]
    for row, cuts, gaps in ((0, bottom_cuts, bottom_gaps), (1, top_cuts, top_gaps)):
        for cell_index in range(4):
            outline = make_outline(row, cuts, gaps, boundary, cell_index)
            name = f"Stone_{face_index}_{row}_{cell_index}"
            material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
            tris += create_stone(name, face_index, outline, random.uniform(0.10, 0.15), material)
            count += 1

for corner_index in range(8):
    face_index = corner_index
    width_first, width_second = corner_widths[corner_index]
    left_boundary = face_boundaries[face_index]
    right_boundary = face_boundaries[(face_index + 1) % 8]
    for row in range(2):
        name = f"Stone_{face_index}_{row}_4"
        material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
        tris += create_corner_stone(name, face_index, row, width_first, width_second, left_boundary, right_boundary, corner_levels[corner_index], random.uniform(0.10, 0.15), material)
        count += 1

result = {"stones": count, "tris": tris}
