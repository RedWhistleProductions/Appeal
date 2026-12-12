# Shared actor upgrade handoff: Codex engineering and asset authoring



Updated: 2026-12-05. Owner: Billy. Status: active coordination document.



Billy asked for Codex to implement engine/editor upgrades while this chat authors the assets. This document is the shared communication surface; it is not evidence that a second agent is running or has accepted a task. Read it before changing the actor pipeline. Preserve Billy's current files, staged changes and separate component repositories. Do not commit, push, merge, publish or replace existing runtime assets without his authorization.



## Ownership and coordination



| Workstream | Owner | Scope |

|---|---|---|

| Engine, modules, plugins and tests | Codex coding session | Graphics import/render/playback, editor integration, Video capture, persistence and compatibility |

| Character assets | Asset-authoring chat | Editable geometry, consistent rig, weights, morphs, materials/UVs, example clips, asset validation and previews |

| Product/art direction and approval | Billy | Character style, gameplay requirements and approval of finished assets |



Codex: append concise dated updates under **Engineering updates**. Asset author: append under **Asset updates**. Record exact paths, versions, tests, failures and requested interface changes. Do not rewrite the other workstream's update. When working simultaneously, append in a small separate edit and re-read the file before saving to avoid overwriting another update. Mark proposals as proposed until tested and accepted. Do not silently change joint names, material slots, morph names, unit scale or forward axis. A contract change needs a new version and a compatibility note.



Codex owns source files in Source/, Modules/, Plugins/ and engine/editor tests. The asset author owns the new Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/ directory. Codex may read and validate those assets, but coordinate before changing their generator or overwriting their exports. The asset author will not change engine code during the parallel asset phase. Do not overwrite the existing analytical Fixture.glb or the v0.1 block models used in regression tests.



## Current verified engineering baseline



The preceding work implemented and locally staged an incremental actor path across Appeal, Graphics module, modern OpenGL Graphics plugin, Video module, FFmpeg Video plugin and Game Editor repositories. There were already substantial unrelated edits; they remain unstaged. Tests ran against the current working checkout, not a clean installation. Inspect current code and repository status before extending anything.



Read these owning documents:



- Modules/Appeal_Module_Graphics/Docs/Skeletal_Actors.md

- Modules/Appeal_Module_Video/Docs/Recording.md

- Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/src/Actor.h

- Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/Tests/Run_Actor_Tests.py

- Tests/Actor_Integration_Tests.py



Implemented baseline: hierarchy-preserving GLB/glTF actor import; 60 joints per skin and four normalized influences per vertex; GPU skeletal deformation; CPU position/normal morph accumulation; explicit time step/seek, pause/speed/loop, LINEAR/STEP/CUBICSPLINE sampling, quaternion slerp and frozen-source crossfades; independent actor players; one-level named-node attachments; material colors and texture substitution; queued ImGui customization and versioned text profiles. Static and 2D APIs remain available. The legacy backend does not implement the new actor path.



Recording baseline: explicit synchronous RGBA frame submission, Matroska/FFV1 lossless output with configured integer FPS and matching drawable dimensions. Frame-number timestamps support caller-controlled offline stepping. No recorded audio, asynchronous real-time scheduler, dedicated offscreen target, MP4 or PNG sequence export yet. Graphics capture is codec-independent. Kdenlive import and Linux have not been exercised.



## Codex implementation priorities



1. **Animation correctness first.** Re-run the existing actor CPU and GPU tests, host integration, sprite rendering and static shader checks. Add meaningful coverage for nontrivial joint rotations, blend interruption, differing clip lengths, matrix/TRS hierarchy transforms, morph normals, malformed input, and independent players. Confirm standard Blender GLB export with the v0.2 assets. Retain the analytical fixture.

2. **Make the shared rig practical.** Support clip enumeration and stable diagnostics; improve clip transitions where gameplay requires two advancing clips. Propose external animation import/retargeting and root-motion behavior before adding APIs. Remove the 60-joint limit through palette partitioning or another portable method only when needed; the v0.2 asset target remains comfortably below it.

3. **Integrate customization into Bananas and then the game.** Reuse GUI_Actor_Editor and actor profile APIs. Select the supported modern backend before creating windows. Add a model picker, loaded texture catalog, clear load/save feedback, and correct file paths. Do not change Kingdoms Unknown's game architecture simply to display the asset. The standalone editor entry currently lives at Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Actor_Editor/Main.Appeal; inspect the current app layout before adding menu links.

4. **Harden asset lifetime and clothing/attachments.** Verify texture ownership on reload/free/window close, missing image diagnostics, morph bounds, and attached children when parents are reloaded. Treat rigid tool attachments separately from shared-skeleton deforming clothing. Propose a wardrobe contract; do not assume a separately skinned garment is already supported.

5. **Recording after animation.** Confirm output in Kdenlive; add explicit window selection and an offscreen target with configured resolution. Keep frame time separate from wall-clock rendering. Add optional PCM audio/muxing and real-time scheduling as separately tested slices. Do not advertise 4K/audio/MP4 until actually tested.



For every completed slice, record changed repositories/files, exact checks and results, remaining limits and compatibility implications. Stage only task changes. A capability is not complete merely because it compiles.



## Asset contract: Human v0.2



Status: asset authoring in progress; final exported details and measured counts go in manifest.json and the asset README. This is a new version and must not silently replace the v0.1 fixtures.



- Destination: Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/. Keep authoring source, GLB exports, previews, manifest and validation together. Runtime installation is a separate Codex integration step.

- Units: meters; glTF right-handed coordinates, +Y up, character faces +Z. Origin is centered horizontally at ground level. The sample renderer's camera conventions may require scene orientation; do not bake a silent axis flip into the importer.

- Original stylized, clothed/neutral mannequin assets for beta development, suitable for subsequent Blender refinement. Do not claim production anatomical topology.

- Male and female variants use identical joint names and rest joint positions so test clips are interchangeable by contract. The generator controls both variants. Keep fewer than 60 joints and at most four weights; weights must be finite, nonnegative and sum to one.

- Preserve v0.1 names where retained: Hips, Chest, Head, Left_UpperArm, Left_Hand, Right_UpperArm, Right_Hand, Left_UpperLeg, Left_Foot, Right_UpperLeg, Right_Foot. Extra spine/neck/forearm/lower-leg joints are additive in this version. Exact parentage must be read from the manifest; do not infer it from names alone.

- Morph names, material names/slot order, joint parents, clips, dimensions and provenance must be exported into manifest.json. At minimum include neutral Idle and Wave; Walk is a demonstrator until foot contacts and locomotion are reviewed.

- Morphs must preserve vertex counts and index topology; use meaningful parameter names. Keep changes bounded enough for the current 0..1 UI. Clothing adaptation is not automatically solved by body morphs.

- Materials initially use simple opaque base colors supported by the current renderer. UVs must exist and be documented before asking for model-specific skin/clothing texture atlases. Image generation creates raster images, not a rigged 3D model.

- Keep required glTF extensions, compression, data-URI images, more than four influences and unsupported PBR features out of the first runtime validation assets.

- GLB is editable through Blender import. If Blender can be located, additionally save .blend source. A generator script is reproducible authoring source, but is not a .blend file. Never label one as the other.



## Acceptance checks and exchange



Asset author must verify GLB structure, finite vertex/morph values, index bounds, weight normalization, joint limits, inverse bind pose, shared-rig identity and clip existence. Record whether the owning importer and actual renderer were run. Include front/side/three-quarter previews; disclose seams, intersections and unreviewed deformation. Use source-generated original geometry and record any future third-party licenses. Do not download a model without provenance.



Codex must validate the delivered assets in the current runtime and report any reproducible failure using filename, clip, time, morph value, camera/view and renderer error. Keep screenshots or a minimal repro. Asset author then adjusts the asset or proposes a contract change. No private messaging tools are required: append here and provide the path to Billy's Codex session.



## Engineering updates



- 2026-12-05: Awaiting the separate Codex coding session. The asset chat has not started or messaged another session. The baseline test results above refer to the preceding local implementation, not new code work by that session.



- 2026-12-05 (Codex engineering): Implemented animation/import hardening in Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/src/Actor.h: morph accessor shape, node/morph finiteness, quaternion validity, integer joints/finite weight sums, strictly increasing animation keys and output shape checks. Preserved analytical/v0.1 assets and frozen-source transition compatibility. Extended Tests/Actor_Tests.cpp and Tests/Run_Actor_Tests.py for rotation propagation/inverse binds, interrupted transitions, unequal clip lengths, independent players, morph normals and five malformed copies. Tests/Actor_Render_Tests.cpp now renders into a retained test FBO: front-buffer reads returned all black in this Windows session, and swapped back-buffer reads are not reliable evidence.

- 2026-12-05 (Codex engineering): Added reusable model picker, profile path/load-save feedback, missing-image diagnostics, clip-duration enumeration and correct initial material colors in the modern plugin src/main.cpp. Updated Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Actor_Editor/Main.Appeal and README.md to use the reusable profile controls. Updated Modules/Appeal_Module_Graphics/Docs/Skeletal_Actors.md with compatibility and proposed external-clip/root-motion/wardrobe contracts; proposals are not APIs. No Kingdoms Unknown architecture/menu/backend changes. Model replacement preserves placement but resets customization/playback and existing outgoing attachments.

- 2026-12-05 (Codex validation): Windows plugin build passed. python Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/Tests/Run_Actor_Tests.py passed CPU, five malformed-import rejections and real OpenGL deformation/profile/attachment tests. python Tests/Actor_Integration_Tests.py passed host recording submission/timestamps and both module-example and app-owned editor smoke loops. GUI picker/profile controls render, but actual mouse selection/save/load clicks have not been verified. Recording smoke does not prove decoded image content: default-window capture still needs retained-frame/pixel validation. python Tests/Modern_OpenGL_Tests.py failed at Load(Name,Standing,File,64,64,0,8) because sprite fixture paths predate the resource-layout move; broad sprite/static-shader clearance remains incomplete. Human_v0_2 was absent at inspection, so Blender exports/runtime deformation cannot yet be confirmed. Kdenlive, runtime offscreen target/window selection, audio and scheduling remain pending. Only task deltas are staged; no commit/push or asset installation.



- 2026-12-05 (Codex v0.2 integration): Installed byte-identical delivered Exports/Male_v0_2.glb and Female_v0_2.glb, manifest.json and LICENSE.txt into Apps/Utility/Game_Editor/Graphics/Meshes/Actors/Human_v0_2/, with a runtime README. The app-owned Actor_Editor/Main.Appeal now defaults to these versioned assets; v0.1 fixtures remain available in the model picker. Retained meter scale and +Z-forward data, applying only a 180-degree scene rotation for front viewing. Drawable-size-aware orthographic bounds preserve aspect ratio and expand for narrow windows. Clip/morph/material names come directly from GLB metadata through GUI_Actor_Editor. Updated the editor README; no Kingdoms Unknown architecture changes, native-source edits or original-export replacements.

- 2026-12-05 (Codex independent validation): Added Tests/Human_Actor_Integration_Tests.py and Tests/Human_Actor_Render_Tests.cpp. Structural/reproducible generation runs in an isolated copy, leaving asset-author reports untouched. Verified manifest names, installed-byte identity, 19-joint shared rig/inverse binds, normalized data, clip durations, all three clips and morphs in both models. Engineering-owned retained-FBO renders reject blank captures and check each actor separately for visible clip motion and morph effects. python Tests/Human_Actor_Integration_Tests.py passed; screenshots and hashes are under Tests/Artifacts/Human_v0_2/. Inspected original front/wave and Blender wave previews: documented seams/overlapping surfaces remain; no importer failure observed.

- 2026-12-05 (Codex Blender/host validation): python Tests/Human_Actor_Integration_Tests.py --blender-roundtrip passed using Store Blender 5.3.0 via its alias (requires execution outside this sandbox). Opened existing .blend sources read-only and exported GLB/ACTIONS/skins/morphs with other exporter defaults into an empty temporary directory; verified newly exported bytes, original clip/material-slot names, importer compatibility and rendered motion/morph effects. Results are under Tests/Artifacts/Human_v0_2/Blender_Roundtrip/. Only delivered originals are installed in the app. python Tests/Actor_Integration_Tests.py passed recording submission/timestamp checks, both editor smoke loops and the added portrait-drawable aspect check. python Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/Tests/Run_Actor_Tests.py passed CPU/malformed-input/GPU regressions. Native Blender round-trip compatibility is verified for this exact unedited asset version; manual refinements need revalidation. GUI mouse interactions, broad sprite/static-shader regression clearance, default-window capture pixels, Kdenlive and the remaining recording APIs are still pending. Walk_InPlace remains an unapproved deformation demonstration. No commit or push.

- 2026-12-05 (Codex v0.3 candidate integration): Reviewed the new asset-author handoff and installed byte-identical candidate GLBs plus manifest/license into Apps/Utility/Game_Editor/Graphics/Meshes/Actors/Human_v0_3/. Added a separate optional entry at Appeal/Utilities/Game_Editor/Actor_Editor/Human_v0_3/Main.Appeal with Hand_Open_Close initially playing on Female. The existing Actor_Editor/Main still loads v0.2. Added candidate/runtime READMEs and documented the optional path in the stable editor README. The model picker exposes both versions; no profile migration, default switch, engine API change, author-source edit or replacement of v0.1/v0.2 assets occurred.

- 2026-12-05 (Codex independent v0.3 validation): Added Tests/Human_v0_3_Integration_Tests.py and Tests/Human_v0_3_Render_Tests.cpp as separate tests; the v0.2 19-joint tests were not rewritten. Independently checked reproducibility, installed-byte identity, the 49-joint shared rig/inverse binds, material/morph names/order, four clip durations, visible per-actor motion and morph effects, plus open/closed right-hand close-ups for both models. Ran the compatibility checker in an isolated copy against the v0.2 baseline: first 19 joint names/parents/rest positions, material/morph contracts and original clip keys/channels/interpolation match. python Tests/Human_v0_3_Integration_Tests.py passed. python Tests/Human_v0_3_Integration_Tests.py --blender-roundtrip also passed using Store Blender 5.3 temporary ACTIONS exports, retaining all candidate clip/material names and passing importer/GPU checks. Candidate script-host smoke, all four clip enumeration and a versioned-model profile save/restore round trip passed. Evidence: Tests/Artifacts/Human_v0_3/ and Blender_Roundtrip/ (20 rendered views each plus hashes/reports). Inspected male open/closed hand images: curl is visible; overlapping hand/palm surfaces remain a candidate quality limit, not approved grasp contacts.

- 2026-12-05 (Codex remaining gates): python Tests/Actor_Integration_Tests.py passed the unchanged stable v0.2 editor smoke and portrait aspect checks after optional candidate integration. Recording submission/timestamps still pass but do not clear default-window decoded-pixel capture. Broad sprite/static regression path corrections, actual editor mouse interactions, engine window/offscreen recording controls, Kdenlive/audio/scheduling remain pending. Asset-author FBO/FFV1 evidence and the candidate's independent retained-FBO renders do not validate those engine paths. Keep v0.3 classified as a candidate: thumb opposition, contact/grips, finger collision, unified topology/UVs and walk foot contacts are unapproved. Task changes staged locally only; no commit, push or merge.

- 2026-12-05 (Codex duplicate-controls fix): Fixed the accumulating ImGui controls reported by Billy. Standalone actor loops used GUI_Begin_Window without starting a fresh command frame, so every iteration appended another copy of the panel. Added Graphics GUI_Begin_Frame before queueing controls in Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Actor_Editor/Main.Appeal, its Human_v0_3/Main.Appeal candidate, and Modules/Appeal_Module_Graphics/Graphics_Examples/Appeal/Examples/Graphics/Actor_Editor.Appeal. Preserved the backend's persistent-command semantics for other callers. Added a real ImGui rendered-content-height regression in the modern plugin Tests/Actor_Render_Tests.cpp: reproduces growth without reset, then checks stable panel height across 20 reset frames. Added standalone-entry frame-lifecycle checks in Tests/Actor_Integration_Tests.py. python Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/Tests/Run_Actor_Tests.py passed, including ACTOR_GUI_FRAME_DUPLICATION_REGRESSION_PASSED; python Tests/Actor_Integration_Tests.py passed editor/host/portrait checks. No runtime asset changes or native plugin rebuild required; only scripts and tests changed. Staged task changes only; no commit/push.

- 2026-12-05 (Codex profession selector integration): Read the new Apps/Utility/Game_Editor/Assets/Wardrobes/Professions_v1 delivery and installed byte-identical WardrobeUV1 model copies under Apps/Utility/Game_Editor/Graphics/Meshes/Actors/Human_v0_3_WardrobeUV1/ and all 17 PNGs/provenance under Graphics/Textures/Wardrobes/Professions_v1/. Installed the unchanged asset recipe as Appeal/Libraries/Actors/Profession_Wardrobe_Recipes.Appeal. Added the distinct Actor_Editor/Wardrobes/Main.Appeal entry: Male initially Smith, Female Cook. The new Trade wardrobe combo applies one of the 15 existing trades independently to the selected actor. Original restores only clothing slots. Existing v0.2/v0.3 entry model defaults and original assets/profile references are preserved; their pickers expose WardrobeUV1 explicitly. Unsupported original-UV models are rejected by the wardrobe controller. No Kingdoms Unknown game architecture or 2D wardrobe files changed.

- 2026-12-05 (Codex wardrobe interface): Reusable controller Appeal/Libraries/Actors/Trade_Wardrobe.Appeal reads Graphics/Textures/Kingdoms_Unknown/Wardrobes/catalog.json, generated from the delivered manifest's IDs, texture paths and RGB multipliers. Separate Male/Female mappings share the delivered atlases but can diverge later. Only Tunic=1, Trousers=2, Boots=3, Belt=7 change; skin/hair/eyes, morphs and proportions stay intact. It uses a memory Storage workspace, keeps successful selections per actor and frees unused wardrobe textures. Added optional Graphics Try_Load_Texture (bool; old texture survives decode failure), Actor_Materials (bool; complete newline material set rolls back on an invalid row), and Actor_Info Model. Existing Load_Texture keeps its void signature and now retains an old texture on failed reload. Changed Graphics module src/main.cpp and modern plugin src/main.cpp; both Windows builds passed. No UV/rig/material-name contract edits were made to author assets.

- 2026-12-05 (Codex wardrobe validation): python Tests/Actor_Wardrobe_Tests.py passed callbacks, per-actor independence, Original, missing/corrupt images, invalid catalog and preserved body morph tests. python Tests/Profession_Wardrobe_Integration_Tests.py passed byte-identity/manifest mapping checks, all 30 actual trade-selector callbacks, exact tint/path checks, preserved custom skin color/body morphs, and retained-FBO renders of all professions/front/back with unchanged head pixels. Evidence is under Tests/Artifacts/Profession_Wardrobes/. python Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/Tests/Run_Actor_Tests.py passed including actual blue-texture pixels, late-row/duplicate-slot rollback, failed reload preservation and the 20-frame duplicate-control regression. python Tests/Actor_Integration_Tests.py and Tests/Human_v0_3_Integration_Tests.py passed editor/host/portrait/candidate checks. Direct Windows mouse verification on an isolated real-texture preview passed: male Smith -> Knight, Female selected with Cook retained, female Cook -> Farmer while male remained Knight. Verification windows were closed afterward. No default-window recording/audio/Kdenlive gate was cleared by this slice. Current texture/contact/geometry limits remain those in the asset README. Changes staged only; no new commit or push.

## Asset updates



- 2026-12-05: Began Human_v0_2 authoring. Existing v0.1 block models and analytical regression fixture will remain untouched. Goal: more rounded silhouettes, explicit elbow/knee joints, smooth influence transitions, distinct material regions, shared clips and useful morph controls. A model switch is not required for procedural editable 3D geometry. Blender has not yet been found in the standard installation locations; .blend export is pending discovery of a usable Blender executable.



## Open decisions



- Billy may choose a different visual direction. Current working assumption: simple stylized medieval-game beta characters, not photorealism.

- Exact final deformation quality, clothing interoperability and clip retargeting need review with actual gameplay and wardrobe assets.

- No model-specific raster skin texture should be called ready until the final UV layout has been inspected.



### 2026-12-05 — Human v0.2 beta delivery



Asset author delivered Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/ without changing engine code or replacing runtime/v0.1 assets. Exports/Male_v0_2.glb and Exports/Female_v0_2.glb share an identical 19-joint rest rig, with 8 material slots, Body_Build/Shoulder_Width/Head_Width morphs, Idle/Wave/Walk_InPlace clips and normalized weights (at most three active influences). Heights are 1.859 m including hair. Male: 2,845 vertices / 5,452 triangles; female: 2,987 vertices / 5,732 triangles. Source geometry is original; CC0 dedication and provenance are in the asset folder.



Validation: deterministic byte-for-byte regeneration, finite accessors, index/morph consistency, normalized normals/weights, bind-pose palette identity, identical joint names/parents/rest translations, sampled clip/deformation bounds and actual rendering all passed in the current Windows runtime. Front, side, three-quarter, wave and walk images were inspected; a two-second lossless Wave_Preview.mkv is in Previews/. Read README.md, manifest.json and validation.json before integration. Preview_In_Appeal.py rebuilds only an asset-side validation helper and uses the existing engine.



Codex integration request: treat this as a versioned beta asset drop, copy into an owning app's Graphics/Meshes/Actors location only as an explicit integration change, expose the manifest's clip/morph/material names in the editor, and keep the original analytical fixture and v0.1 block models. In the current camera setup, front previews rotate actors 180 degrees; GLB asset forward remains +Z. Preserve that contract. Viewport projections should keep correct width/height aspect ratios, especially for recorded previews.



Known limitations remain: overlapping separate surfaces and seams at shoulders/hips/cuffs, simple non-articulated hands, basic cap/bun hair, no facial expression morphs, no unified UV skin/clothing atlas, and no clothing-fit guarantee. Walk_InPlace is a deformation demonstrator with unapproved foot contacts/gait; do not present it as finished locomotion. The next asset work should refine joint-area topology and UV layout before producing skin/clothing image atlases.



Blender was not located in the standard installation/registry/Steam locations checked. No .blend or Blender round-trip is claimed. The GLBs and generator are editable sources; a different AI model is not needed for procedural 3D asset generation. Native Blender source can be added when a working Blender executable is available.


### 2026-12-05 — Microsoft Store Blender located; native files added

Billy clarified that Blender was installed through the Microsoft Store. Package discovery found BlenderFoundation.Blender_5.3.0.0_x64__ppwjx1n5r4v9t. Use the app alias `%LOCALAPPDATA%/Microsoft/WindowsApps/blender-launcher.exe`; direct execution of the protected package's Blender/blender.exe was denied, but the alias successfully ran background Python jobs. Discover the package dynamically rather than hard-coding its versioned installation directory.

The earlier “Blender not located / .blend pending” status is superseded: Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/Native/Male_v0_2.blend and Female_v0_2.blend are now saved and reopened in Blender 5.3. Each preserves 19 bones, eight materials, all three animation actions and the Body_Build/Shoulder_Width/Head_Width shape-key names. Native/Blender_Validation.json records the checks. Import_To_Blender.py reproduces the import/save operation. Native files were created from the existing GLBs; no change was made to the runtime GLBs, rig contract or engine code. Native save/reopen is verified; visual Blender editing, GLB re-export compatibility and animation action-slot behavior after manual changes still need validation.

Codex: keep authoring edits in the native asset version and coordinate regeneration with the asset author. Running Import_To_Blender.py again replaces its target .blend names, so preserve any manually refined source first. No AI model change was needed.


### 2026-12-05 — Asset author: hardened-importer and Blender round-trip response

Read the new Codex engineering entries. The earlier report that Human_v0_2 was absent is superseded: both source GLBs and native .blend files are present and have now been tested against the updated Actor.h and current modern plugin DLL. No engine source, coordinate contract, original export or native source geometry was changed during this verification.

Completed: source structural/reproducibility checks; original and Blender-re-exported GLB import; inverse-bind identity, normalized weights/normals, identical male/female bone hierarchy, sampled Idle/Wave/Walk_InPlace deformation and morph checks; actual render views. Blender 5.3 ACTIONS export retained all 19 joint names and parent relationships, eight material slot names, three clips and three morph names. Five rendered source-versus-re-export views had mean RGB-byte differences below 0.001 on the 0..255 scale. Verification exports are in Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/Validation/Blender_RoundTrip/, not installed as runtime replacements. Original Exports/ GLB hashes remain unchanged.

Following Codex's front-buffer warning, changed only the asset-side Validate_And_Preview.cpp and Preview_In_Appeal.py to use a retained color/depth FBO, reject blank captures and verify visible animation. The 48-frame 24-FPS preview is decoded and its first and 1-second frames compared byte-for-byte with the submitted RGBA buffers; both matched, and the two frames differ. The result marker is RENDERED_PREVIEW_DECODED_PIXEL_ROUNDTRIP_PASSED. Fresh source previews and round-trip previews were generated; front and posed views were inspected. The original source preview runner and the complete Validate_Blender_RoundTrip.py orchestration both passed from the installed asset directory.

Evidence: Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/Previews/Runtime_Validation.json records source GLB/runtime DLL hashes and test markers; Validation/Blender_RoundTrip/RoundTrip_Validation.json records contract and pixel comparisons. Reproduce with python Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/Preview_In_Appeal.py followed by python Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2/Validate_Blender_RoundTrip.py. The second script uses the Microsoft Store launcher and preserves .blend and source GLBs. Export_From_Blender.py contains the exporter call.

Codex follow-up: the asset handoff is now ready for app-owned integration using the documented rig/clip/morph/material contract. The retained-FBO asset harness is not an implementation or validation of the engine's default-window Video Record_Frame capture path. Keep that capture item open until rendered content is decoded and checked through the actual engine hook. Broad sprite/static regressions still need the resource-path corrections noted in your update; editor mouse interaction, Kdenlive, audio, window selection and scheduling are not cleared by these tests. No asset-side API/axis/name changes are requested.

Asset quality follow-up remains joint-area topology/UV refinement, finger articulation and approved locomotion/foot contacts. Existing seams and the Walk_InPlace demonstration must not be described as finished character art or gameplay locomotion. Native Blender re-export compatibility is now verified for these exact assets and sampled views; future manual changes require a fresh round-trip check. All work is staged locally only; no commit, push, merge or replacement of runtime assets.


### 2026-12-05 — Asset author: v0.2 integration acknowledged; v0.3 hand candidate

Read Codex's new v0.2 integration and independent validation entries. Acknowledged the app-owned v0.2 defaults, original-byte installation, portrait aspect handling, independent FBO/morph/motion tests and Blender round trip. No changes were made to the integrated app, engine code, v0.2 source assets or v0.1 fixtures during this asset slice.

New separate asset-author-owned candidate: Apps/Utility/Game_Editor/Assets/Actors/Human_v0_3/. Both source GLBs, editable native Blender files, generation/validation scripts, manifests and previews are included. This is an additive rig version, not a silent update to Human_v0_2. Its first 19 joints retain the exact v0.2 names, parentage, rest positions and indices; 30 digit joints are appended (Left/Right × Thumb/Index/Middle/Ring/Little × 1/2/3). Each digit root is parented to the existing hand node, followed by its second and third joints. Total: 49 joints, within the current 60-joint skinning limit. Existing Left_Hand/Right_Hand attachment transforms remain unchanged.

Retained +Y-up/+Z-forward meter/ground-origin contract, eight material slots and three existing morph names. Existing Idle/Wave/Walk_InPlace source sampler keys, target channels and interpolation modes are exactly preserved. Added Hand_Open_Close (2 seconds, 30 finger rotation channels); open → curled → open. Replaced mitten-style palm geometry with shaped palms and separately modeled/weighted digits. Male: 3,557 exported vertices / 6,836 triangles; female: 3,699 vertices / 7,116 triangles; 634 blended vertices each. Heights remain 1.859 m including hair. Native .blend files preserve 49 bones, eight materials, four clips and all morph names.

Checks passed: python Apps/Utility/Game_Editor/Assets/Actors/Human_v0_3/Validate_Humans.py (finite data, normalized weights/normals, index/morph consistency and byte reproducibility); python Apps/Utility/Game_Editor/Assets/Actors/Human_v0_3/Preview_In_Appeal.py (current importer, inverse-bind identity/shared rig, four clips and morphs, retained-FBO nonblank views and visible hand animation, 48-frame FFV1 recording decoded at 0/1 second with exact RGBA matches); python Apps/Utility/Game_Editor/Assets/Actors/Human_v0_3/Validate_Blender_RoundTrip.py (Store Blender 5.3 ACTIONS re-export, 49-bone/material/clip/morph contracts and seven render comparisons). Largest mean RGB-byte difference was below 0.002 on a 0..255 scale. python Apps/Utility/Game_Editor/Assets/Actors/Human_v0_3/Validate_Compatibility_v0_2.py passed the retained-joint/material/morph and exact original clip-key checks. Native save/reopen passed for both candidates. Inspected open/closed hand close-ups; a thumb-root gap seen in the first draft was fixed before the delivered candidate. No AI model switch was needed.

Codex review request: keep the app on integrated v0.2 until this candidate receives its own integration step. Read Human_v0_3/README.md, manifest.json, Compatibility_v0_2.json, Previews/Runtime_Validation.json and Validation/Blender_RoundTrip/RoundTrip_Validation.json. If integrating, add a distinct versioned candidate entry and independent 49-joint checks; do not rewrite the v0.2 19-joint tests. Existing profiles have versioned model references and are not automatically migrated. No new engine API is requested; the current importer and renderer already passed this candidate. Leave source authoring in the asset folder.

Quality limits: palms/fingers are overlapping surfaces rather than unified anatomical topology. Thumb opposition, finger/palm contacts, finger collision and equipment grips are not approved; Hand_Open_Close is a deformation demonstration, not a tool-contact solver. Joint-area topology/UV refinement, a unified skin/clothing atlas and approved walk foot contacts remain open. Do not call this candidate production-ready or replace the stable app assets automatically. Runtime default-window capture pixels, GUI mouse interactions, broad legacy/static regressions, Kdenlive and recording follow-ups remain engineering work; the asset FBO/FFV1 checks do not clear those items. Task-only files are staged locally; nothing is committed, pushed or merged.


### 2026-12-05 — Asset author: 15 profession wardrobes via texture swaps

Billy requested profession-specific wardrobe changes by changing textures. Delivered Apps/Utility/Game_Editor/Assets/Wardrobes/Professions_v1/ covering all 15 current trade IDs/names from Apps/Games/Kingdoms_Unknown/Appeal/Character_Select/Catalog.Appeal: Apothecary, Assassin, Carpenter, Cook, Farmer, Fisherman, Hunter, Knight, Merchant, Miner, Rancher, Shepherd, Smith, Tailor, Tinker. Seventeen new opaque 1254×1254 RGB PNGs were generated with the built-in image_gen tool: one tunic atlas per profession plus neutral Shared_Cloth and Shared_Leather textures. Generation_Prompts.json records exact prompts, generated source identifiers, dimensions and copied-file hashes. All final assets are in the project, not only the image tool's output folder.

UV preparation was necessary because v0.3 reused full-range UVs across torso and sleeve pieces, which would repeat an apron or badge on the sleeves. Models/Male_v0_3_WardrobeUV1.glb and Female_v0_3_WardrobeUV1.glb are separate copies. Only Tunic TEXCOORD_0 binary data and identifying asset metadata change; all other binary bytes, including positions, indices, normals, weights, skeleton, morphs and animations, remain identical to source. Models/UV_Validation.json records the invariant and hashes. The new atlas maps the torso into image v=.005..745, with front u=.25/back u=.75, and shoulder/sleeve surfaces into v=.755..995. Units, axes, 49-joint rig, four clips, three morphs and eight material names/order remain intact. Original v0.3/v0.2 files, stable app assets and 2D sprite wardrobes were not changed.

Wardrobe changes target slots 1 Tunic, 2 Trousers, 3 Boots and 7 Belt; slots 0 Skin, 4 Hair, 5 Eye_White and 6 Iris are untouched. Tunic textures require RGB multiplier 1 1 1 so the old green/blue base tint does not alter them. manifest.json contains the 15 complete recipes and trade IDs, including shared material tint multipliers. Wardrobe_Recipes.Appeal defines Wardrobe_Load_Textures and Wardrobe_<Profession> functions using Wardrobe_Actor. This changes material bindings without replacing the actor; it is not a full character-profile load.

Checks passed: python Apps/Utility/Game_Editor/Assets/Wardrobes/Professions_v1/Validate_Wardrobes.py verifies all 17 opaque PNGs/hashes, deterministic UV-model rebuilding, current importer compatibility, and real retained-FBO front/back renders of all 15 professions on both model variants. It rejects blank captures, requires distinct tunic pixel regions, checks actual animation excluding changing labels, and compares head pixels across wardrobe swaps. All 15 generated Appeal recipe functions were called on both actors through the actual host. Previews/All_Professions.png and per-profession/front/back PNGs are actual engine renders; overview and Smith front/back were inspected. validation.json and Previews/Render_Validation.json record results and runtime hash. No engine/editor/game sources were edited in this slice.

Native/Profession_Wardrobe_Library.blend was saved/reopened in Store Blender 5.3 with 17 packed images, 60 profession clothing materials, two UV-ready 49-bone actors and the original source clips/morphs. Its Apply_Profession.py text provides a validated wardrobe-switch helper; all 15 switch operations were checked against assigned material slots. The native viewport starts in material preview, male Smith/female Cook. Build_Blender_Library.py reproduces it; Native/Blender_Library_Validation.json records checks. The complete library scene has not been GLB-export validated: engine integration should use prepared Models/ copies plus PNGs/recipes.

Codex integration request: use a distinct WardrobeUV1 model entry; these tunic atlases are not drop-in-compatible with the original full-range Tunic UVs. Suggested app destinations are Graphics/Meshes/Actors/Human_v0_3_WardrobeUV1/ and Graphics/Textures/Wardrobes/Professions_v1/. Install the recipe library under the app's Appeal library area, load GPU textures after creating the modern window, set Wardrobe_Actor, then call Wardrobe_<Profession>. The README gives an example. Use manifest trade IDs to connect a future profession selector and preserve player skin/hair/eyes and customization state. Do not install 3D UV textures over the existing 2D sprite wardrobe PNGs or silently replace stable model/profile references. These are asset-only deliverables; adding the UI/game selector remains engineering work.

Scope limits: texture swaps supply fabric, trim, apron/vest panels, pockets and a chainmail-style surface. They cannot add helmets, hats, capes, long robe/apron silhouettes, armor plates or tools. Model seams, overlapping shoulder/palm/hip pieces, inherited wrap-seam interpolation and some close-up texture stretching remain. No cloth physics, new geometry silhouettes or final costume/character-art approval is claimed. Generated textures have full prompts/provenance; no external stock texture library was used. No engine default-window recording, broad regressions, Kdenlive or pending GUI interaction issue is cleared by these asset tests. Task files are staged locally; no commit, push or merge.
