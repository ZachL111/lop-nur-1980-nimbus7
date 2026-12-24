import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util, json
from scipy import ndimage as ni
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
J=lambda f: json.load(open(W+f))
s=load(); lat,lon,T=s['lat'],s['lon'],s['t4']; x,y=xy(lat,lon); X,Y=x+9,y+2; la,lo=ll(X,Y); D=dist_outline(la,lo); cell=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(y,axis=1)*np.gradient(x,axis=0))
z=ground(ni.uniform_filter(GZ,3),la,lo); r1=s['r1']/np.maximum(np.cos(s['sza']*P),.1); d37=s['t3']-T
tt=np.linspace(0,1,60); OX=np.concatenate([AX[i]+(np.roll(AX,-1)[i]-AX[i])*tt for i in range(len(AX))]); OY=np.concatenate([AY[i]+(np.roll(AY,-1)[i]-AY[i])*tt for i in range(len(AY))])
def describe(m,an):
    j=np.unravel_index(np.argmin(np.where(m,D,1e9)),D.shape); q=np.argmin(np.hypot(OX-X[j],OY-Y[j])); o=ll(OX[q],OY[q]); c0=np.unravel_index(np.argmin(np.where(m,T,1e9)),T.shape); w=cell[m]; c=ll(np.average(X[m],weights=w),np.average(Y[m],weights=w))
    h=max(0,(286-T[c0])/6.3+1); return dict(distance_km=round(float(D[j])),direction_deg=round(float(azim(o[0],o[1],la[j],lo[j]))),nearest=[round(float(la[j]),2),round(float(lo[j]),2)],centre=[round(float(c[0]),2),round(float(c[1]),2)],size_km2=round(float(w.sum())),samples=int(m.sum()),coldest_K=round(float(T[m].min()),1),deepest_below_surroundings_K=round(float(-an[m].min())),median_r063_percent=round(float(np.median(r1[m]))),median_37_minus_108_K=round(float(np.median(d37[m]))),cut_by_swath_edge=bool(m[:,408].any()),rough_top_height_km=round(float(h),1),height_displacement_km=round(float(h*np.tan(s['vza'][c0]*P))))
# local surroundings
cl=np.load(W+'clouds.npz'); L1=[describe(cl['lab']==k,cl['A']) for k in range(1,int(cl['lab'].max())+1) if cell[cl['lab']==k].sum()>=500]; L1.sort(key=lambda d:d['distance_km'])
# scene-wide clear-ground reference
Th=T+6.3*(np.maximum(z,0)-1000)/1000; q=D<1100; M=np.c_[np.ones(q.sum()),X[q]/500,Y[q]/500,(X[q]/500)**2,(X[q]*Y[q])/250000,(Y[q]/500)**2]; b=Th[q]; w=np.ones(len(b),bool)
for _ in range(25): c=np.linalg.lstsq(M[w],b[w],rcond=None)[0]; r=b-M@c; w=(r>-7)&(r<9)
an=np.full(T.shape,np.nan); an[q]=b-M@c; lab,n=ni.label((an<=-30)&(D<900),structure=np.ones((3,3))); L2=[describe(lab==k,an) for k in range(1,n+1) if cell[lab==k].sum()>=500]; L2.sort(key=lambda d:d['distance_km'])
A3=np.load(W+'A300.npy'); lab3,n3=ni.label(A3<=-30,structure=np.ones((3,3))); L3=[describe(lab3==k,A3) for k in range(1,n3+1)]; L3.sort(key=lambda d:d['distance_km'])
print('local surroundings:'); [print('  ',d) for d in L1[:5]]; print('scene-wide clear ground:'); [print('  ',d) for d in L2[:7]]; print('smaller ones (local), nearest five:'); [print('  ',d) for d in L3[:5]]
g25,n25=ni.label(A3<=-25,structure=np.ones((3,3))); near=[describe(g25==k,A3) for k in range(1,n25+1) if cell[g25==k].sum()>=500]; near.sort(key=lambda d:d['distance_km']); print('>= 25 K colder, >= 500 km2:',near[0])
an0=np.load(W+'anom.npz'); Am,Dm=an0['A'],an0['D']; I=Dm<=0; st=J('stats.json'); pt=J('pointing.json')
g,ng=ni.label((Am<=-4)&I,structure=np.ones((3,3))); weak=[]
for k in range(1,ng+1):
    m=g==k; e=describe(m,Am); weak.append({kk:e[kk] for kk in ('centre','size_km2','samples','coldest_K','deepest_below_surroundings_K','median_r063_percent','median_37_minus_108_K')}|dict(deepest_exact_K=round(float(Am[m].min()),1)))
weak.sort(key=lambda d:d['deepest_exact_K'])
print('weak cold places (<= -4 K):'); [print('  ',w_) for w_ in weak]
inj=[r for f in ('inject_main.json','inject_size200.json','inject_size500.json','inject_size1000.json') for r in J(f)]
out=dict(
 file=dict(satellite='NOAA-6',gac_filename='NSS.GHRR.NA.D80290.S0225.E0411.B0677374.GC'),
 q1_time=dict(first_line_utc='1980-10-16T02:57:22.2',last_line_utc='1980-10-16T02:57:55.7',file_lines_0based=[3846,3913],with_corrected_positions=dict(first='02:57:23.2',last='02:57:56.7',lines=[3848,3915]),one_pass=True,within_300km=dict(lines=[3756,4004],missing=0,repeated=0,out_of_order=0,flagged=0,note='one 1.5 km step in the stored positions between lines 3935 and 3936, 64 km from the outline'),gaps_elsewhere=['2 lines at 03:16:44.7','8 lines at 03:36:33.7'],flagged_elsewhere=[16,8548,8549,8550,8551]),
 q2_coverage=dict(valid_share_108=1.0,samples_in_area=1628,view_zenith_deg=[48.3,54.6,59.9],sun_zenith_deg=[62.0,63.6,65.0],step_along_scan_km=[8.2,10.6,13.7],step_between_lines_km=3.3,sample_sees_km={'48.3deg':[7.4,1.6],'54.6deg':[9.4,1.8],'59.9deg':[12.0,2.0]},ground_really_seen_share=0.49,unseen_strip_between_lines_km=1.5,max_distance_to_nearest_sample_centre_km=6.9,samples_per_500km2_disc_min_median=[7,14]),
 q3_position=dict(definition='true position = position in the file + shift',best_shift_km=dict(east=9,north=2),error_km=dict(east=3,north=3),height_field_windows={k:dict(E=round(v['E'],1),N=round(v['N'],1),sE=round(v['sE'],1),sN=round(v['sN'],1)) for k,v in pt['windows'].items()},lake_model_at_area=pt['lake_model'],lakes_used=26,orbit_elements_at_nadir=dict(along_track_km=-6.0,toward_east_side_km=3.3,seconds=-0.9),lake_model_at_nadir=dict(along_track_km=round(pt['along_track_nadir_km'],1),toward_east_side_km=round(pt['roll_mrad']*.8193,1)),changes_answer_to_q4=False,tested_shifts_km=dict(east=[-20,30],north=[-20,20],coldest_in_outline_K=[275.47,276.97])),
 q4_content=dict(statistics_K={k:{a:round(b,2) if isinstance(b,float) else b for a,b in v.items()} for k,v in st.items() if isinstance(v,dict)},surroundings_definition='median of the height-corrected 10.8 um temperature (6.3 K per km, ground height averaged over the sample) of all original samples 20-60 km away',samples_colder_by={'10':0,'15':0,'20':0,'30':0},deepest_K=-9.0,anomaly_sd_K=1.3,weak_cold_places=weak,area_cloud='none seen',ring_0_300km_share=J('surround.json')['sectors'],ring_share_total=dict(clear=.947,cloud_less_than_30K=.040,cloud_30K_or_more=.009,cold_ground_or_snow=.004),nearest_cloud=dict(distance_km=102,position=[42.82,91.04])),
 q5_hidden=dict(max_reflectance_063_percent=38.6,max_37_minus_108_K=23.0,artificial_clouds_rule='at least one sample 10 K or more colder than its surroundings (never met in the real area)',artificial_clouds=[dict(size_km2=r['size'],top_K=r['top'],emissivity=r['eps'],places=r['n'],found_share=round(r['p10'],3),deepest_median_K=round(r['deep_med'],1),deepest_weakest_case_K=round(r['deep_weak'],1)) for r in inj],thin_wide_clouds=J('thin.json'),low_warm_clouds=[dict(size_km2=a,cover=b,reflectance_percent=c_,found_share=round(e,2)) for a,b,c_,d_,e in J('lowcloud.json')]),
 q6_nearest_cold_groups=dict(local_surroundings_20_100km=L1[:5],scene_wide_clear_ground=L2[:7],smaller_nearest=L3[:5],nearest_25K_500km2=near[0]))
json.dump(out,open(W+'result.json','w'),indent=1); print('ok')
