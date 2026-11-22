import bpy
import bmesh
import math
import random

random.seed(7)

RF = 4.158
HALF_FACE = RF * math.tan(math.radians(22.5))
Z_TOP = 1.25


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


def partition(start, end, count, target=None):
    if target is None:
        target = end - start
    weights = [random.uniform(0.9, 1.1) for _ in range(count)]
    total = sum(weights)
    values = [start]
    for weight in weights[:-1]:
        values.append(values[-1] + target * weight / total)
    values.append(start + target)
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


def boundary_function(cuts):
    values = [0.625 + random.uniform(-0.08, 0.08) for _ in cuts]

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


def point_distance(first, second):
    return math.hypot(second[0] - first[0], second[1] - first[1])


def move_toward(first, second, distance):
    length = point_distance(first, second)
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
        incoming = move_toward(point, previous, min(cut, point_distance(point, previous) * 0.32))
        outgoing = move_toward(point, following, min(cut, point_distance(point, following) * 0.32))
        result.extend((incoming, outgoing))
    return result


def make_outline(row, cuts, gaps, boundary, index):
    left_cut = cuts[index]
    right_cut = cuts[index + 1]
    left_gap = gaps[index]
    right_gap = gaps[index + 1]
    left_base = left_cut + left_gap * 0.5
    right_base = right_cut - right_gap * 0.5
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
        return chamfer_outline(points, (0, 1, 2, 4))
    bottom_left = (left_bottom, boundary(left_bottom))
    bottom_right = (right_bottom, boundary(right_bottom))
    bottom_mid_u = (bottom_left[0] + bottom_right[0]) * 0.5
    bottom_mid = (bottom_mid_u, boundary(bottom_mid_u) - random.uniform(0.02, 0.05))
    top_left = (left_top, Z_TOP)
    top_right = (right_top, Z_TOP)
    points = [bottom_left, bottom_mid, bottom_right, top_right, top_left]
    return chamfer_outline(points, (0, 2, 3, 4))


def to_world(face_index, radius, u, z):
    angle = math.radians(45.0 * face_index)
    normal = (math.cos(angle), math.sin(angle), 0.0)
    tangent = (-math.sin(angle), math.cos(angle), 0.0)
    return (normal[0] * radius + tangent[0] * u, normal[1] * radius + tangent[1] * u, z)


def create_stone(name, face_index, outline, depth, material):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    back_vertices = [bm.verts.new(to_world(face_index, RF, u, z)) for u, z in outline]
    front_vertices = [bm.verts.new(to_world(face_index, RF + depth, u, z)) for u, z in outline]
    bm.verts.ensure_lookup_table()
    bm.faces.new(tuple(reversed(back_vertices)))
    front_face = bm.faces.new(tuple(front_vertices))
    for index in range(len(outline)):
        bm.faces.new((back_vertices[index], back_vertices[(index + 1) % len(outline)], front_vertices[(index + 1) % len(outline)], front_vertices[index]))
    bmesh.ops.bevel(bm, geom=list(front_face.edges), offset=0.05, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    mesh.update(calc_edges=True)
    mesh.calc_loop_triangles()
    for polygon in mesh.polygons:
        polygon.use_smooth = False
        polygon.material_index = 0
    object_value = bpy.data.objects.new(name, mesh)
    windmill.objects.link(object_value)
    return len(mesh.loop_triangles)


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
if foundation is not None and hasattr(foundation.data, "materials"):
    foundation.data.materials.clear()
    foundation.data.materials.append(mortar)
    for polygon in foundation.data.polygons:
        polygon.material_index = 0

count = 0
tris = 0

for face_index in range(8):
    if face_index == 6:
        segments = ((-HALF_FACE, -1.45), (1.45, HALF_FACE))
        for segment_index, (start, end) in enumerate(segments):
            cuts = [start, end]
            boundary = boundary_function([start, end])
            gaps = [random.uniform(0.09, 0.13), random.uniform(0.09, 0.13)]
            for row in range(2):
                outline = make_outline(row, cuts, gaps, boundary, 0)
                name = f"Stone_{face_index}_{row}_{segment_index}"
                material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
                tris += create_stone(name, face_index, outline, random.uniform(0.14, 0.20), material)
                count += 1
        continue
    start = -HALF_FACE
    end = HALF_FACE
    edge_gap = random.uniform(0.09, 0.13)
    internal_gaps = [random.uniform(0.09, 0.13) for _ in range(3)]
    bottom_cuts = partition(start + edge_gap, end - edge_gap, 4)
    top_cuts = stagger_cuts(bottom_cuts, start + edge_gap, end - edge_gap)
    boundary = boundary_function(sorted(set(bottom_cuts + top_cuts)))
    bottom_gaps = [edge_gap] + internal_gaps + [edge_gap]
    top_gaps = [edge_gap] + [random.uniform(0.09, 0.13) for _ in range(3)] + [edge_gap]
    for row, cuts, gaps in ((0, bottom_cuts, bottom_gaps), (1, top_cuts, top_gaps)):
        for cell_index in range(4):
            outline = make_outline(row, cuts, gaps, boundary, cell_index)
            name = f"Stone_{face_index}_{row}_{cell_index}"
            material = random.choices(stone_materials, weights=stone_weights, k=1)[0]
            tris += create_stone(name, face_index, outline, random.uniform(0.14, 0.20), material)
            count += 1

result = {"stones": count, "tris": tris}
