# InfiniteObjectLab · #060 papaya · pilot4 surface pass

Build a stills-only comparison. Keep the pilot's existing silhouette, cutting mesh, transforms, release, timings, counters and hold. No external assets. Keep the dark spot at 6000 K, rim 0.12, exposure +0.3, existing board and dark environment, AgX Punchy and the current camera path. The strongest highlight belongs on the seeds. Keep the peel broad and satin, with smaller broken reflections on the wet cut.

**Source limits.** I read CHATGPT_TASK.md and the main branch material, scoring, powder and realism code. GitHub returned 404 for output/previews/for_chat_claude/papaya_pilot/README.md and recipes/queue/060_papaya_photo_pilot.json on main and the PR #1 branch. Read those two local files before applying. Verify an egg with a circular/elliptical YZ section, narrow end +X, cross-cut at X=0, and point attribute `rest` in metres from Z=0 to H. If pilot3 already replaces the cap, disable its **shader override** for pilot4. Keep existing physical seeds if present and shade them separately as described below.

## 1 · Opt in and preserve the score lines

In a local copy of the pilot recipe set top-level `"papaya4": true`, `"p4_dof": false`, `"p4_fast": false`. Leave the originals untouched. Append both functions below to scripts/materials.py. All RGB values are **scene linear**. One scene unit is one metre. All undocumented sockets keep Blender defaults. Blender creates the output and Principled link on enabling nodes.

~~~python
def prepare_papaya4(recipe, size):
    if recipe.get("papaya4") is not True:
        return
    m = recipe["material"]
    cfg = dict(size=tuple(size), egg=recipe["object"].get("egg"),
               fast=bool(recipe.get("p4_fast",False)))
    for key in ("outer","inside"):
        m[key]["_p4"] = cfg
    m["powder_colors"] = [[.088,.235,.014],[.98,.465,.027],
                          [.79,.092,.035],[1.,.285,.084],[.006,.004,.003]]
    m.setdefault("powder_look",{})["shares"] = [.06,.10,.35,.40,.09]


def papaya4(name, size, egg, skin=False, fast=False):
    import bpy
    from rounds_plan import egg_taper
    X, W, H = map(float, size)
    k = float(egg or 0)
    f0 = egg_taper(0., k)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat["papaya4"] = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    def put(sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, sock)
        else:
            sock.default_value = v
    def node(kind, ins=(), **props):
        a = nt.nodes.new("ShaderNode" + kind)
        for key, v in props.items():
            setattr(a, key, v)
        for key, v in ins:
            put(a.inputs[key], v)
        return a.outputs
    def setb(key, v):
        put(b.inputs[key], v)
    def op(kind, a, c):
        return node("Math", [(0,a),(1,c)], operation=kind)[0]
    def mul(a,c): return op("MULTIPLY",a,c)
    def add(a,c): return op("ADD",a,c)
    def inv(a): return op("SUBTRACT",1.,a)
    def sq(a): return mul(a,a)
    def fade(a,lo,hi):
        return node("MapRange", [(0,a),(1,lo),(2,hi),(3,0.),(4,1.)],
                    interpolation_type="SMOOTHSTEP", clamp=True)[0]
    def vec(kind,a,c):
        return node("VectorMath", [(0,a),(1,c)], operation=kind)[0]
    def mix(t,a,c):
        return node("MixRGB", [(0,t),(1,a),(2,c)])[0]
    def noise(p,s,d=2):
        return node("TexNoise", [("Vector",p),("Scale",s),("Detail",d),
                    ("Roughness",.57),("Distortion",0.)],noise_dimensions="3D")
    def vor(p,s,feature="F1"):
        return node("TexVoronoi", [("Vector",p),("Scale",s),("Randomness",.86)],
                    voronoi_dimensions="3D",feature=feature,distance="EUCLIDEAN")["Distance"]
    def bump(h,strength,dist,prev=None):
        args = [("Height",h),("Strength",strength),("Distance",dist)]
        if prev is not None:
            args.append(("Normal",prev))
        return node("Bump",args)["Normal"]

    p = node("Attribute",attribute_name="rest")["Vector"]
    xyz = node("SeparateXYZ",[(0,p)])
    u = mul(xyz[0],2/X)
    setb("Metallic",0.)
    setb("Transmission Weight",0.)
    setb("IOR",1.43 if skin else 1.36)
    setb("Coat IOR",1.36 if skin else 1.335)
    setb("Subsurface Radius",(1.,.52,.24))
    setb("Subsurface Scale",.00038 if skin else .00165)
    setb("Sheen Weight",0.)
    if skin:
        cloud = noise(p,78,3)["Fac"]
        fine = noise(p,620,2)["Fac"]
        t = fade(add(u,mul(add(cloud,-.5),1.36)),-.58,.88)
        col = mix(t,(.98,.465,.027,1),(.088,.235,.014,1))
        col = mix(mul(.39,fade(cloud,.48,.74)),col,(.77,.59,.048,1))
        bruise = fade(noise(p,172,2)["Fac"],.66,.775)
        col = mix(mul(.68,bruise),col,(.235,.077,.012,1))
        spot = mul(inv(fade(vor(p,510),.085,.19)),fade(fine,.36,.56))
        col = mix(spot,col,(.064,.022,.006,1))
        pore = noise(p,2850,1)["Fac"] if not fast else fine
        normal = bump(add(fine,mul(-.45,spot)),.36,.00016)
        if not fast:
            normal = bump(pore,.28,.000052,normal)
        setb("Subsurface Weight",.085)
        setb("Roughness",add(.405,add(mul(.22,fine),mul(.09,bruise))))
        setb("Coat Weight",.065)
        setb("Coat Roughness",.36)
        setb("Specular IOR Level",.40)
    else:
        y = mul(xyz[1],2/W)
        z = mul(add(xyz[2],-H/2),2/H)
        f = mul(f0,add(1.,mul(u,k)))
        radial2 = op("DIVIDE",add(sq(y),sq(z)),sq(f))
        rim = fade(add(sq(u),radial2),.76,.995)
        q2 = add(sq(mul(u,1/.62)),mul(radial2,1/.45))
        broad = noise(p,135,2)
        warp = vec("MULTIPLY",vec("SUBTRACT",broad["Color"],(.5,.5,.5)),
                   (.0015,.0015,.0015))
        w = vec("ADD",p,warp)
        chamber = inv(fade(add(q2,mul(add(broad["Fac"],-.5),.14)),.968,1.032))
        fibre = noise(vec("MULTIPLY",w,(.19,1.,2.35)),1020,1)["Fac"]
        wet = fade(fibre,.33,.68)
        meat = mix(fade(broad["Fac"],.29,.71),(.79,.092,.035,1),(1.,.285,.084,1))
        meat = mix(mul(.26,wet),meat,(1.,.396,.135,1))
        meat = mix(mul(.74,rim),meat,(1.,.55,.148,1))
        d = vor(w,355)
        dome = inv(fade(d,.05,.635))
        gap = fade(vor(w,355,"DISTANCE_TO_EDGE"),.006,.06) if not fast else 1.
        gel = mul(chamber,mul(gap,inv(fade(d,.545,.705))))
        core = mul(gel,inv(fade(d,.405,.575)))
        col = mix(chamber,meat,(.245,.045,.009,1))
        col = mix(gel,col,(.055,.032,.015,1))
        col = mix(core,col,(.0028,.0021,.0017,1))
        normal = bump(mul(fibre,inv(gel)),.32,.000093)
        normal = bump(add(mul(-.48,chamber),mul(dome,gel)),.57,.0011,normal)
        setb("Subsurface Weight",mul(inv(gel),add(.19,mul(.13,rim))))
        setb("Roughness",add(mul(inv(gel),add(.215,mul(.175,wet))),mul(.145,gel)))
        setb("Coat Weight",add(.17,mul(.81,gel)))
        setb("Coat Roughness",add(.185,mul(-.106,gel)))
        setb("Specular IOR Level",.48)
    setb("Normal",normal)
    setb("Coat Normal",normal)
    setb("Base Color",col)
    return mat
~~~

In rounds.main immediately after reading size, before any materials or powder rounds are built, call `materials.prepare_papaya4(recipe, size)`. At the start of materials.outer_from_recipe after its docstring insert the following guard.

~~~python
    if "_p4" in spec:
        return papaya4(name, skin=True, **spec["_p4"])
~~~

At the corresponding point in materials.inside_from_recipe use the following. The actual size matters because rounds.py inflates inside_half along X for legacy layers.

~~~python
    if "_p4" in spec:
        return papaya4(name, skin=False, **spec["_p4"])
~~~

In rounds.lines_material replace the two lines starting at `base_rough =` with this block. The original reads the socket's constant even when a texture drives it. Keep the existing Base Color and Normal chaining, grooves and score flashes.

~~~python
    if mat.get("papaya4"):
        r = _src(b.inputs["Roughness"])
        nt.links.new(M("ADD",r,M("MULTIPLY",mask,M("SUBTRACT",.90,r))),b.inputs["Roughness"])
    else:
        base_rough = b.inputs["Roughness"].default_value
        nt.links.new(M("ADD", M("MULTIPLY", mask, 0.9 - base_rough), base_rough), b.inputs["Roughness"])
~~~

In **both** material loops in realism.apply insert `if m.get("papaya4"): continue` before processing m. Leave lighting active. Skip any local pilot skin or flesh overrides and crumbly_edges for tagged materials. Keep the existing outer.color fallback for the scoring code. Check the final graph after scene setup. The peel Roughness should still trace through the score mix to noise.

## 2 · How the cut reads

- **Peel** uses a noisy longitudinal gradient. At negative X the ripe end is gold. At positive X it becomes olive green. Large irregular discolouration, smaller brown marks and roughly 0.35 mm pore spacing break up the silhouette's smooth reflections. The bump distances are 160 and 52 microns before strength. Low coat weight supplies the satin reflection. Fabric sheen stays zero.
- **Flesh** uses an anisotropic 3D fibre field so even the transverse cut has irregular detail. Wet valleys reflect more sharply. The red scattering scale is 1.65 mm, green 0.858 mm and blue 0.396 mm. The lighter outer band raises SSS weight from 0.19 to 0.32 for a soft translucent edge. This relies on light reaching the edge. Eevee approximates scattering and may show less through-light than Cycles. Avoid emission or glass transmission on the pulp.
- **Seed chamber** occupies 45% of the central ellipse before slight noise. Radius is sqrt(0.45) = 0.671 times each local semi-axis. A 45% radius would cover only 20%. The field narrows to zero at ±0.62 of half-length, so tips contain flesh. Voronoi sites spaced about 2.82 mm apart share one warped coordinate for black cores and moist amber rims. A second distance field separates adjacent domes. Clear coat IOR 1.335, weight 0.98 and roughness 0.079 at the centre give each dome its own highlight. The bump is optical. It cannot create cavity parallax, cast real seed shadows or enclose a seed in refracting gel. If separate seed meshes already exist, suppress the procedural domes by setting gel and core to zero via a Value node, retain the dark membrane and give those seeds the core colour, roughness .145, coat .98, coat roughness .079 and coat IOR 1.335. Avoid double seeds.
- **Cubes** must retain the shared skin and inside graphs. Keep original rest coordinates on every split vertex and use the inside slot on every new face. Do not normalise per fragment. Verify that a single seed straddling two pieces divides at the cut and stays attached as they move.

## 3 · Grain and heap materials

Keep both existing powder paths. Full-sized chunks use the exact graphs above. Submillimetre particles use a cheaper version of the same finishes. The five bands are green peel, gold peel, salmon, bright pulp and seed. Their shares govern fallback and ridge shading. Grains with source positions use their own classification. The 45% chamber area includes membrane and changes along X, so the whole heap should contain fewer black grains.

In powder_round._source_colour insert this block **just before the final return g**, after existing random draws so other animation randomness stays in sequence. Confirm the five colours and five shares were set before constructing the powder object. The earlier length check must pass.

~~~python
        if recipe.get("papaya4") is True:
            from rounds_plan import egg_taper
            k = recipe["object"].get("egg") or 0.
            u = P[:,0]*2/X
            f = egg_taper(0.,k)*(1+k*u)
            q2 = (u/.62)**2 + ((2*P[:,1]/W)**2+(2*P[:,2]/H-1)**2)/(.45*f*f)
            # Stable per-source variation without consuming any physics RNG.
            a = np.mod(np.sin(P @ np.array([1871.,3253.,4219.]))*43758.5453,1.)
            peel = np.where(u + .27*(a-.5) > .15,0,1)
            pulp = np.where(a < .47,2,3)
            return vals[np.where(is_skin,peel,np.where((q2 < 1)&(a < .71),4,pulp))]
~~~

In powder.powder_material immediately before return mat add the following. This reuses the same pick socket as Base Color for instanced gcol and for the ridge Voronoi pattern. The new links replace random gloss with finish by material. Keep existing geometry, grain count and motion. The ridge keeps the existing world-space approximation. Do not use world coordinates for airborne grains.

~~~python
    if recipe.get("papaya4") is True:
        mat["papaya4"] = True
        for key, values in [
            ("Roughness",(.54,.48,.33,.285,.17)),
            ("Coat Weight",(.055,.065,.13,.17,.78)),
            ("Coat Roughness",(.36,.36,.20,.19,.105)),
            ("Subsurface Weight",(0.,0.,.045,.045,0.))]:
            r = nt.nodes.new("ShaderNodeValToRGB")
            r.color_ramp.interpolation = "CONSTANT"
            for i,(stop,v) in enumerate(zip(sorted(e,key=lambda a:a.position),values)):
                t = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(stop.position)
                t.position = stop.position
                t.color = (v,v,v,1)
            nt.links.new(pick,r.inputs["Fac"])
            nt.links.new(r.outputs["Color"],b.inputs[key])
        b.inputs["Subsurface Scale"].default_value = .00012
        b.inputs["Subsurface Radius"].default_value = (1.,.52,.24)
        b.inputs["Sheen Weight"].default_value = 0.
        b.inputs["Coat IOR"].default_value = 1.335
        if bump_src is not None:
            bump.inputs["Strength"].default_value = .28
            bump.inputs["Distance"].default_value = grain*.24
            nt.links.new(bump.outputs["Normal"],b.inputs["Coat Normal"])
~~~

Verify that the local particle code still sets gcol as a FLOAT and reads it through INSTANCER. If all grains are green, inspect gcol propagation before changing the palette. Only the source-aware route preserves original locations. Random loose grains and the proxy heap preserve the distribution.

## 4 · Halving focus only

Append this function to materials.py. At the end of rounds.main's set_frame after updating vertex positions call it as below. For any special close-up camera override, call after the final camera transform instead. Use the production lens, framing and 45° elevation. The focus plane follows the midpoint of the two moving cut faces, measured along camera −Z. Aperture opens over six frames after the cut, closes over the final five and stays off in later rounds.

~~~python
def papaya4_focus(cam, b, f, rd):
    import bpy
    import numpy as np
    from mathutils import Vector
    dof = cam.data.dof
    dof.use_dof = False
    if rd.get("release") != "halves" or b is None:
        return
    cut = rd["cut_list"][-1]["frame"]
    t = max(0., min(1., (f-cut)/6., (rd["end"]-f)/5.))
    if t <= 0:
        return
    obj = b["obj"]
    cap = np.abs(b["rest"][:,0]) < .00015
    if not cap.any():
        raise ValueError("Check the pilot cut plane before enabling DOF")
    bpy.context.view_layer.update()
    p = np.empty((len(obj.data.vertices),3),dtype=np.float32)
    obj.data.vertices.foreach_get("co",p.ravel())
    # Centre each cap separately to avoid favouring a denser half.
    centres = []
    for i in np.unique(b["pid"][cap]):
        v = p[cap & (b["pid"] == i)]
        centres.append((v.min(0)+v.max(0))*.5)
    target = obj.matrix_world @ Vector(np.mean(centres,axis=0).tolist())
    view = cam.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
    dof.focus_object = None
    dof.focus_distance = max(.001,-(view.inverted() @ target).z)
    dof.aperture_blades = 7
    dof.aperture_ratio = 1.
    dof.aperture_fstop = 1./((1.-t)/64. + t/8.)
    dof.use_dof = True
~~~

~~~python
        if recipe.get("papaya4") is True and recipe.get("p4_dof"):
            materials.papaya4_focus(cam, built.get(cur["round"]), f, cur)
~~~

Enable p4_dof only for the second comparison. Start at f/8. If either seed bed goes soft, change the last divisor from 8 to 11, then 16. If both are sharp and the background still competes, try 5.6. Keep the frame with better seed detail. Check the transition at normal playback speed.

## 5 · Dark render and time gate

**Production candidate** — Eevee, existing ray tracing on, 1080 × 1920 at 100%, 30 fps, 24 render samples, existing motion blur rules. Keep template ray-tracing denoise settings. No Cycles/OIDN pass on Eevee. Use four samples for framing only. Avoid extra light rigs, volumetrics, texture downloads and extra subdivisions.

**Reference only** — try one matching still in Cycles if Metal is available on the Mac. Select Metal GPU, adaptive sampling on, 32 maximum samples, minimum 8, threshold .06, OpenImageDenoise with albedo and normal, four total bounces, two diffuse, two glossy, zero transmission, caustics off. Compare edge scattering and contact shadows. Check for lost pores or smeared seeds. Cycles can cost more time and unified memory, and still denoising may flicker in motion. Do not schedule Cycles without passing the same timing and motion checks.

**M1 8 GB** — the reported 1.5–2 hours for roughly 1,015 frames implies about 5.3–7.1 seconds per frame on average for prior work. This is no timing guarantee for pilot4. Plug in, pause competing test jobs without interrupting production, warm up shaders once, then time five consecutive frames each at opening, split, settled halves, dense cubes and peak heap. Include updates, render and file write. Record cold compile separately, median, p95, maximum and memory pressure. Target p95 ≤9 s and maximum ≤10 s with no sustained swapping. If over budget, try 16 Eevee samples, then p4_fast true to remove the second Voronoi and pore bump, then disable DOF. Recheck seed separation and temporal shimmer after each change. Test ray tracing off last against the dark baseline. Keep the original production preset if the trade-off fails.

## 6 · Deliver the comparison before release

1. Read the local README for try2b frame IDs. Match events if timing differs. Make matched crops for whole peel, first exposed flesh, settled halves, moving chunks and settled 10K heap. Keep exposure and crop identical.
2. Show try2b, the current pilot and pilot4 with DOF off. The current pilot isolates surface changes from PR #1's shape fix. Add one pilot4 DOF-on inset for the split. Include 100% peel and seed crops.
3. Reject broad white plastic streaks, uniform orange caps, dots that slide, duplicated seed clusters, black confetti on every tip, or a flat single-colour heap. Check a short motion strip for highlights crawling between frames. Confirm the chamber boundary covers 40–50% of the central face using a temporary white chamber mask against black pulp, counting only cut-face pixels.
4. Report timing and QC with the images. Keep #060 on hold for review.

**Validation scope** — Blender 4.3.2 factory background tests built all four skin/flesh quality variants, exercised the main branch score wrapper with minimal test inputs, constructed both powder graphs with the optional realism hook stubbed and exercised source classification and focus on synthetic data. No pilot scene, Mac timing or production Blender 5.3 render was available here. Run the local still checks before judging the look.
