# UE5 evaluation handoff

The files were checked in Blender 4.3.2. Unreal Editor was unavailable. No .uasset, UE project, performance profile or validated UE import is included.

1. In a disposable test project, import FBX/LOD0.fbx as a skeletal mesh with a new skeleton. Disable animation and automatic material import. Preserve vertex colours. Check the single root and any extra armature node, handedness, forward direction and scale before accepting. Source faces Blender −Y with Z up. Expected total bounds height is about 164.7 cm including shoes and hair. Do not assume a centimetre multiplier is needed.
2. Load LOD1–3 as separate levels of the same mesh. The provisional desktop budgets are 130,000 / 64,999 / 29,999 / 12,500 triangles. Inspect eyes, garment intersections and finger outlines at each transition. Reduction was automatic. Screen thresholds need hardware profiling. Cherifa_Study.fbx is an alternate multipart export with 149,788 triangles.
3. Rebuild materials per ../Materials/Notes.md. Check UV seams and missing UVs on procedural parts before using maps. Inspect normals at open edges. Verify the skin colour attribute separately.
4. The rest hierarchy uses pelvis, three spine bones, neck, head, paired limbs and digit chains. Review shoulder, cuff, skirt, jaw and wrist weights manually. Four influences were targeted on joined levels. No mannequin, MetaHuman DNA, ARKit or Live Link Face mapping is included. Eye and jaw bones are placeholders for control development.
5. Before production, validate a physics asset, cloth collisions, IK chains, retarget pose, Control Rig and Animation Blueprint separately. No such configuration has been tested. The geometry includes concealed body surfaces. Inspect penetration and remove hidden faces only on a derivative mesh.

[Official Epic skeletal mesh FBX pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-skeletal-mesh-pipeline-in-unreal-engine), undated, consulted 15 December 2026. Primary workflow reference. See SkeletalMesh/Checks.json for measured Blender round trips.
