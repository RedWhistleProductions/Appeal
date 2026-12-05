# Human v0.3 candidate — articulated hands

This separate candidate adds original articulated hands to the Human v0.2 beta
characters. The integrated v0.2 asset folder and app installation are unchanged.
No engine API changes are required to load this candidate with the current actor
importer. Integration remains a separate Codex-owned review step.

## Contract and changes

The first 19 joints keep the v0.2 names, parents, rest positions and indices.
Thirty joints are appended: Left/Right × Thumb/Index/Middle/Ring/Little × 1/2/3.
For example Right_Index_1 is parented to Right_Hand; Right_Index_2 to
Right_Index_1; Right_Index_3 to Right_Index_2. The same applies to the other
digits and left hand. Read all positions and parents from manifest.json.

Both variants use exactly the same 49-joint rest rig. Units remain meters, +Y up,
facing +Z, with a ground-centered origin. Existing material slot names/order and
Body_Build/Shoulder_Width/Head_Width morphs are retained. Existing Idle, Wave and
Walk_InPlace clips retain their previous channels/key values; Hand_Open_Close
(2 seconds, open → curled → open) is added. Right_Hand and Left_Hand attachment
origins remain unchanged. Existing v0.2 profiles are not automatically migrated
because model references/versioned filenames differ.

Hands now have a shaped palm and five individual tapered digit surfaces. Each
digit has three bones and blended influences around its joints. No vertex uses more than three active
influences; all weights are normalized. No required glTF extensions,
compressed geometry, new material slots or unsupported shader features are used.

Male: 3,557 exported vertices / 6,836 triangles. Female: 3,699 vertices / 7,116
triangles. Both remain 1.859 meters tall including hair, with 634 blended vertices.
Original CC0 geometry, rig, morphs and clips; no third-party model/texture library.

## Source and checks

Generate_Humans.py is the reproducible standard-library authoring source.
Validate_Humans.py checks finite data, indices, normalized normals/weights,
morph dimensions, clip names and byte-identical regeneration. The native helper
checks the current actor importer, bind palette identity, shared rig, four clips
at multiple times, morph deformation, retained-FBO rendering and actual movement.
The recorded hand clip is decoded at 0 and 1 second and compared byte-for-byte
with submitted RGBA frames. Blank captures are rejected.

```text
python Assets/Actors/Human_v0_3/Generate_Humans.py
python Assets/Actors/Human_v0_3/Validate_Humans.py
python Assets/Actors/Human_v0_3/Preview_In_Appeal.py
python Assets/Actors/Human_v0_3/Validate_Blender_RoundTrip.py
```

See validation.json, Previews/Runtime_Validation.json,
Native/Blender_Validation.json and Validation/Blender_RoundTrip/ for the checks
actually performed. Structural checks do not re-run Blender or the renderer.
The preview runner builds only an asset-side helper. No engine sources are edited.
Blender conversion/round-trip scripts use the Store alias and temporary exports.
Do not regenerate Native .blend files over manual edits without preserving them.

Previews include full-body front/side/three-quarter/wave/walk views, open/closed
hands, right-hand close-ups and Hand_Open_Close_Preview.mkv. These are actual
Appeal renders. They use a retained FBO, not default-window Video Record_Frame
capture. The latter remains an engineering follow-up.

## Limits

The fingers/palm are overlapping separate surfaces, not a unified anatomical
hand mesh. Thumb opposition and palm/finger/tool contacts are not approved.
Hand_Open_Close is a deformation demonstration, not a finished grasp or contact
solver. No tendons, nail material, finger collision or IK is included. Some poses
can show seams/intersections. Body/cuff/hip seams and simple hair remain from
v0.2. The walk is still an unapproved deformation demonstration. UVs are still
per-surface overlapping ranges, with no unified skin/wardrobe atlas; no raster
textures are claimed ready. Do not describe this candidate as production character
art. Further work should refine hand-joint transitions and the surface layout
before baking skin textures or approving equipment grips.

The existing engine supports 60 joints per skin; this version uses 49. Adding
more joints requires an explicit contract/version change and capacity review.
Do not silently install this candidate over v0.2 or overwrite its test fixtures.

## Recorded candidate validation — 2026-12-05

The source structural/reproducibility checks, installed native importer/FBO
preview runner, and complete Blender round-trip runner all passed on Windows.
Native Blender 5.3 saved/reopened 49 bones, eight materials, four animation
actions and the three morph names in both .blend files. Round-trip exports
preserved all 49 bone names/parent relationships and material/clip/morph names.
Mean RGB-byte differences in seven sampled full-body/hand views were below
0.002 on a 0..255 scale. The rendered Hand_Open_Close recording's first and
1-second frames match decoded RGBA exactly and differ from each other.
Open and closed hand close-ups were inspected; an initial thumb-root gap was
fixed before this final candidate was generated. Surfaces remain separate.

Validate_Compatibility_v0_2.py additionally checks the first 19 manifest joints,
material and morph order, and exact sampler key values/target channels/interpolation
of all three original clips in both source GLBs. It passed. It reads the sibling
Human_v0_2 folder (or --baseline PATH) and writes Compatibility_v0_2.json.
The integrated v0.2 files and all engine/editor sources were left unchanged.
This candidate has not been installed into the app or approved as final art.
