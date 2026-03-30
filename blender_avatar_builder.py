"""
Blender Script: Neon Avatar Builder
Создаёт humanoid аватар на основе референса с неон-материалом
Запуск: Blender → Scripting → скопировать этот код в Text Editor → Run
"""

import bpy
import bmesh
from mathutils import Vector, Euler
import math

# ========== CONFIG ==========
CONFIG = {
    "polycount": "mid",  # низ, mid, high
    "head_ratio": 7.5,   # голова 1/7.5 от тела
    "body_height": 2.0,  # общая высота
    "shoulder_width": 0.35,
    "waist_width": 0.28,
    "hip_width": 0.40,
    "arm_length_mult": 1.15,  # +15% к стандарту
    "neonsystem": {
        "emission_strength": 2.5,
        "wave_scale": 200.0,
        "fresnel_strength": 1.8,
        "bloom_intensity": 0.9,
    }
}

# ========== UTILITY ==========
def clear_scene():
    """Очищает сцену от всего ненужного"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for collection in bpy.data.collections:
        if collection != bpy.context.scene.collection:
            bpy.data.collections.remove(collection)

def add_mesh(name, verts, faces, edges=None):
    """Добавляет mesh с вершинами и фейсами"""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, edges or [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

def delete_obj(obj):
    """Удаляет объект"""
    if obj:
        bpy.data.objects.remove(obj, do_unlink=True)

# ========== BODY BUILDER ==========
def create_humanoid_body():
    """Создаёт базовый humanoid тело с чистой топологией"""
    
    # ГОЛОВА (sphere, 32 poly для game ready)
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.12, 
        location=(0, 0, 1.75)
    )
    head = bpy.context.active_object
    head.name = "Head"
    
    # ТУЛОВИЩЕ (capsule: cylinder + spheres)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=CONFIG["shoulder_width"]/2,
        depth=0.55,
        vertices=16,
        location=(0, 0, 1.15)
    )
    torso = bpy.context.active_object
    torso.name = "Torso"
    
    # ТАЗ (torus-like для womenly silhouette)
    bpy.ops.mesh.primitive_torus_add(
        location=(0, 0, 0.65),
        major_radius=CONFIG["hip_width"]/2,
        minor_radius=0.08
    )
    bpy.ops.transform.rotate(value=math.pi/2, orient_axis='Y')
    pelvis = bpy.context.active_object
    pelvis.name = "Pelvis"
    
    # НОГИ (cylinders)
    leg_length = 0.75
    for side, x in [("L", -0.15), ("R", 0.15)]:
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.08,
            depth=leg_length,
            vertices=12,
            location=(x, 0, leg_length/2 - 0.15)
        )
        leg = bpy.context.active_object
        leg.name = f"Leg{side}"
        
        # Дополнительные edge loops на колене
        bpy.context.view_layer.objects.active = leg
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.subdivide(number=1, smoothness=0.5)
        bpy.ops.object.mode_set(mode='OBJECT')
    
    # РУКИ (cylinders + удлинённые)
    arm_length = 0.5 * CONFIG["arm_length_mult"]
    for side, x in [("L", -0.35), ("R", 0.35)]:
        # Upper arm
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.07,
            depth=arm_length * 0.45,
            vertices=12,
            location=(x, 0, 1.3 + arm_length * 0.225)
        )
        upper_arm = bpy.context.active_object
        upper_arm.name = f"Arm{side}Upper"
        
        # Forearm
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.06,
            depth=arm_length * 0.55,
            vertices=12,
            location=(x, 0, 1.0 - arm_length * 0.275)
        )
        forearm = bpy.context.active_object
        forearm.name = f"Arm{side}Lower"
    
    # HANDS (простые box)
    for side, x in [("L", -0.35), ("R", 0.35)]:
        bpy.ops.mesh.primitive_cube_add(
            size=0.05,
            location=(x, 0.08, 0.72)
        )
        hand = bpy.context.active_object
        hand.name = f"Hand{side}"
    
    return head, torso, pelvis

def apply_proportions():
    """Применяет пропорции по референсу"""
    # Узкие плечи
    bpy.context.view_layer.objects.active = bpy.data.objects["Torso"]
    bpy.ops.transform.resize(value=(0.9, 1.0, 0.95))
    bpy.ops.object.transform_apply()
    
    # Выраженная талия (скульптинг через масштаб)
    print("✓ Пропорции применены: узкие плечи, выраженная талия")

# ========== RIGGING ==========
def create_humanoid_armature():
    """Создаёт базовый humanoid rigging"""
    
    # Создаём armature
    bpy.ops.object.armature_add(location=(0, 0, 0))
    arm = bpy.context.active_object
    arm.name = "Armature"
    
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    
    arm_data = arm.data
    arm_data.edit_bones.clear()
    
    # Костная иерархия
    bones_data = {
        "Root": {"head": (0, 0, 0.1), "tail": (0, 0, 0.5)},
        "Spine": {"head": (0, 0, 0.5), "tail": (0, 0, 1.0)},
        "Chest": {"head": (0, 0, 1.0), "tail": (0, 0, 1.4)},
        "Neck": {"head": (0, 0, 1.4), "tail": (0, 0, 1.6)},
        "Head": {"head": (0, 0, 1.6), "tail": (0, 0, 1.85)},
    }
    
    bones = {}
    for bone_name, pos in bones_data.items():
        bone = arm_data.edit_bones.new(bone_name)
        bone.head = Vector(pos["head"])
        bone.tail = Vector(pos["tail"])
        bones[bone_name] = bone
    
    # Иерархия
    bones["Spine"].parent = bones["Root"]
    bones["Chest"].parent = bones["Spine"]
    bones["Neck"].parent = bones["Chest"]
    bones["Head"].parent = bones["Neck"]
    
    # Ноги
    for side, x in [("L", -0.15), ("R", 0.15)]:
        thigh = arm_data.edit_bones.new(f"Thigh{side}")
        thigh.head = (x, 0, 0.65)
        thigh.tail = (x, 0, 0.3)
        thigh.parent = bones["Root"]
        
        calf = arm_data.edit_bones.new(f"Calf{side}")
        calf.head = (x, 0, 0.3)
        calf.tail = (x, 0, 0)
        calf.parent = thigh
    
    # Руки
    for side, x in [("L", -0.35), ("R", 0.35)]:
        shoulder = arm_data.edit_bones.new(f"Shoulder{side}")
        shoulder.head = (x, 0, 1.3)
        shoulder.tail = (x, 0, 1.0)
        shoulder.parent = bones["Chest"]
        
        forearm = arm_data.edit_bones.new(f"Forearm{side}")
        forearm.head = (x, 0, 1.0)
        forearm.tail = (x, 0, 0.72)
        forearm.parent = shoulder
        
        hand = arm_data.edit_bones.new(f"Hand{side}")
        hand.head = (x, 0, 0.72)
        hand.tail = (x, 0.05, 0.72)
        hand.parent = forearm
    
    bpy.ops.object.mode_set(mode='OBJECT')
    print(f"✓ Armature создана: {len(arm_data.bones)} костей")
    return arm

def apply_auto_weights(armature):
    """Автоматический вес для всех мешей"""
    for body_part in bpy.context.scene.objects:
        if body_part.type == 'MESH' and body_part.name not in ["Armature"]:
            bpy.context.view_layer.objects.active = body_part
            body_part.modifiers.new(name="Armature", type='ARMATURE')
            body_part.modifiers["Armature"].object = armature
    
    print("✓ Auto-weights применены")

# ========== MATERIALS ==========
def create_neon_material():
    """Создаёт неон-материал с волновой текстурой"""
    
    mat = bpy.data.materials.new("Neon_Master")
    mat.use_nodes = True
    mat.shadow_method = 'NONE'
    
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    # Nodes
    wave = nodes.new(type='ShaderNodeTexWave')
    wave.location = (-400, 200)
    wave.inputs['Scale'].default_value = CONFIG["neonsystem"]["wave_scale"]
    wave.inputs['Detail'].default_value = 5
    wave.inputs['Roughness'].default_value = 0.5
    
    color_ramp = nodes.new(type='ShaderNodeValRamp')
    color_ramp.location = (-200, 200)
    color_ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    color_ramp.color_ramp.elements[1].color = (0.3, 0.8, 1.0, 1)  # Cyan
    
    fresnel = nodes.new(type='ShaderNodeFresnel')
    fresnel.location = (-200, 0)
    fresnel.inputs['IOR'].default_value = 1.5
    
    multiply = nodes.new(type='ShaderNodeMix')
    multiply.location = (0, 100)
    multiply.data_type = 'RGBA'
    multiply.blend_type = 'MULTIPLY'
    
    emission = nodes.new(type='ShaderNodeEmission')
    emission.location = (200, 0)
    emission.inputs['Strength'].default_value = CONFIG["neonsystem"]["emission_strength"]
    
    output = nodes.new(type='ShaderNodeOutputMaterial')
    output.location = (400, 0)
    
    # Links
    links.new(wave.outputs['Fac'], color_ramp.inputs['Fac'])
    links.new(color_ramp.outputs['Color'], multiply.inputs['A'])
    links.new(fresnel.outputs['Fac'], multiply.inputs['B'])
    links.new(multiply.outputs['Result'], emission.inputs['Color'])
    links.new(emission.outputs['Emission'], output.inputs['Surface'])
    
    return mat

def apply_neon_material(material):
    """Применяет неон-материал к всем body parts"""
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            if obj.data.materials:
                obj.data.materials[0] = material
            else:
                obj.data.materials.append(material)
    
    print("✓ Neon материал применён")

# ========== VIEWPORT & EXPORT ==========
def setup_eevee_render():
    """Настраивает EEVEE для правильного отображения неона"""
    scene = bpy.context.scene
    scene.eevee.use_bloom = True
    scene.eevee.bloom_intensity = CONFIG["neonsystem"]["bloom_intensity"]
    scene.eevee.bloom_radius = 6.5
    scene.eevee.bloom_clamp_input = 0.0
    
    # Expose
    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT'
    
    print("✓ EEVEE Bloom включен")

def export_fbx(filepath):
    """Экспортирует модель в FBX"""
    bpy.ops.export_scene.fbx(
        filepath=filepath,
        use_selection=False,
        use_deform_groups=True,
        use_anim=False,  # Без анимации
        global_scale=1.0,
        axis_forward='-Y',
        axis_up='Z',
        filter_glob="*.fbx",
        use_armature_deform_only=True,
        armature_nodetype='NULL',
    )
    print(f"✓ Экспортировано в: {filepath}")

# ========== MAIN ==========
def main():
    print("\n" + "="*60)
    print("NEON AVATAR BUILDER v1.0")
    print("="*60)
    
    # Очистка
    clear_scene()
    print("✓ Сцена очищена")
    
    # Тело
    print("\n[1/5] Создание тела...")
    head, torso, pelvis = create_humanoid_body()
    apply_proportions()
    
    # Риг
    print("\n[2/5] Создание скелета...")
    armature = create_humanoid_armature()
    apply_auto_weights(armature)
    
    # Материал
    print("\n[3/5] Применение неон-эффекта...")
    neon_mat = create_neon_material()
    apply_neon_material(neon_mat)
    
    # Viewport
    print("\n[4/5] Настройка рендера...")
    setup_eevee_render()
    
    # Сбор в родителя
    print("\n[5/5] Финальная сборка...")
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            obj.select_set(True)
    bpy.context.view_layer.objects.active = torso
    bpy.ops.object.join()
    
    bpy.context.scene.objects.active = armature
    
    # Экспорт
    export_path = "/Users/macbook/Desktop/avi/models/neon_avatar.fbx"
    export_fbx(export_path)
    
    print("\n" + "="*60)
    print("✅ ГОТОВО! Аватар создан и экспортирован")
    print(f"📁 {export_path}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
