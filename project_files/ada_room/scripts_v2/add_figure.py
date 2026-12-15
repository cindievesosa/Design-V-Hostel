# add the wheelchair figure (decimated, untextured) to a cutaway scene json
# usage: add_figure.py scene_in.json mesh.npz scene_out.json x y heading_deg height_ft
import sys,json,numpy as np,trimesh
S=json.load(open(sys.argv[1])); M=np.load(sys.argv[2]); x,y,hd,H=map(float,sys.argv[4:8])
V=M['v'].astype(float); F=M['f']
s=H/(V[:,1].max()-V[:,1].min())
# model: y up, facing +z  ->  world: up Z, facing +x (heading 0), model x -> world +y
W=np.c_[V[:,2],V[:,0],V[:,1]]*s
W[:,2]-=W[:,2].min()
W[:,0]-=(W[:,0].min()+W[:,0].max())/2; W[:,1]-=(W[:,1].min()+W[:,1].max())/2
a=np.radians(hd); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
W=W@R.T+[x,y,0.02]
m=trimesh.Trimesh(W,F,process=True)
fa=m.face_adjacency; ang=m.face_adjacency_angles
crease=fa[ang>np.radians(55)]
S['meshes']=[dict(v=m.vertices.tolist(),f=m.faces.tolist(),n=m.face_normals.tolist(),adj=m.face_adjacency.tolist(),adje=m.face_adjacency_edges.tolist(),
                  crease=m.face_adjacency_edges[ang>np.radians(55)].tolist(),c='#FBFBF9')]
json.dump(S,open(sys.argv[3],'w')); print('faces',len(m.faces),'bounds',m.bounds.round(2).tolist())
