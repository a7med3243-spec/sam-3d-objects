"""Write a Bambu Studio project 3MF (objects with parts, one spool per part, all settings inside).
   Each object's meshes sit in their own file with UUIDs: the program's window refuses a file that keeps them in the main model."""
import zipfile,uuid,numpy as np
HEAD='<?xml version="1.0" encoding="UTF-8"?>\n'
NS='<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">'
REL='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
MODEL='http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'
def write(path,objs,plate="Plate",project=None):
    """objs: [(name, [(part name, mesh, spool)], [(x, y, turn in degrees)])]; parts share the object's own axes, z = 0 on the bed"""
    n=1; files=[]; res=[]; items=[]; cfg=[]; inst=[]; ident=100; U=lambda a:f"{a:08x}-61cb-4c03-9d28-80fed5dfa1dc"
    for k,(name,parts,places) in enumerate(objs,1):
        f=f"3D/Objects/object_{k}.model"; ids=[]; out=[]
        for pn,m,e in parts:
            v="".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a,b,c in m.vertices); t="".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in m.faces)
            out.append(f'<object id="{n}" p:UUID="{U(n*65536)}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'); ids.append((n,pn,e,len(m.faces))); n+=1
        files.append((f,HEAD+NS+'<metadata name="BambuStudio:3mfVersion">1</metadata><resources>'+"".join(out)+'</resources><build/></model>'))
        oid=n; n+=1; res.append(f'<object id="{oid}" p:UUID="{U(oid)}" type="model"><components>'+"".join(f'<component p:path="/{f}" objectid="{i}" p:UUID="{U(i*65536+1)}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for i,*_ in ids)+'</components></object>')
        cfg.append(f'<object id="{oid}"><metadata key="name" value="{name}"/><metadata key="extruder" value="{parts[0][2]}"/>'+"".join(f'<part id="{i}" subtype="normal_part"><metadata key="name" value="{pn}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{e}"/><mesh_stat face_count="{c}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/></part>' for i,pn,e,c in ids)+'</object>')
        for j,(x,y,a) in enumerate(places):
            c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); items.append(f'<item objectid="{oid}" p:UUID="{U(ident*4096)}" transform="{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {x:.3f} {y:.3f} 0" printable="1"/>')
            inst.append(f'<model_instance><metadata key="object_id" value="{oid}"/><metadata key="instance_id" value="{j}"/><metadata key="identify_id" value="{ident}"/></model_instance>'); ident+=1
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr("[Content_Types].xml",HEAD+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="png" ContentType="image/png"/><Default Extension="gcode" ContentType="text/x.gcode"/></Types>')
        z.writestr("_rels/.rels",HEAD+REL+f'<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{MODEL}"/></Relationships>')
        z.writestr("3D/3dmodel.model",HEAD+NS+'<metadata name="Application">BambuStudio-02.09.02.62</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>'+"".join(res)+f'</resources><build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">'+"".join(items)+'</build></model>')
        z.writestr("3D/_rels/3dmodel.model.rels",HEAD+REL+"".join(f'<Relationship Target="/{f}" Id="rel-{i}" Type="{MODEL}"/>' for i,(f,_) in enumerate(files,1))+'</Relationships>')
        for f,x in files: z.writestr(f,x)
        if project: z.writestr("Metadata/project_settings.config",project)
        z.writestr("Metadata/model_settings.config",HEAD+'<config>'+"".join(cfg)+f'<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value="{plate}"/><metadata key="locked" value="false"/><metadata key="filament_map_mode" value="Auto For Flush"/><metadata key="filament_maps" value="{" ".join(["1"]*max(e for _,p,_ in objs for *_,e in p))}"/>'+"".join(inst)+'</plate></config>')
