import sys, os, shutil, numpy as np, pycolmap
src, out = sys.argv[1], sys.argv[2]; f, k1 = float(sys.argv[3]), float(sys.argv[4])
os.makedirs(out + '/sparse', exist_ok=True); dbp = out + '/database.db'; shutil.copy(src, dbp)
db = pycolmap.Database.open(dbp); cam = db.read_all_cameras()[0]; cam.params = np.array([f, 960.0, 540.0, k1]); cam.has_prior_focal_length = True; db.update_camera(cam); db.close()
opt = pycolmap.IncrementalPipelineOptions(); opt.num_threads = 4; opt.min_num_matches = 15; opt.multiple_models = True
opt.ba_refine_focal_length = False; opt.ba_refine_extra_params = False; opt.ba_refine_principal_point = False
recs = pycolmap.incremental_mapping(dbp, '/tmp/vggt/lgflip/images', out + '/sparse', opt)
for k, r in recs.items():
    ts = sorted(round(97 + int(im.name[2:6]) / 6, 2) for im in r.images.values())
    print('model', k, 'imgs', r.num_reg_images(), 'pts', r.num_points3D(), 'cam', [c.params.round(4).tolist() for c in r.cameras.values()], 'reproj %.3f' % r.compute_mean_reprojection_error())
    print('   t:', ts)
