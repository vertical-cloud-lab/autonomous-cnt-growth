import sys, os, time, pycolmap, numpy as np
root = sys.argv[1]; outname = sys.argv[2] if len(sys.argv) > 2 else 'sparse'
db = os.path.join(root, 'database.db'); out = os.path.join(root, outname); os.makedirs(out, exist_ok=True)
t0 = time.time()
opt = pycolmap.IncrementalPipelineOptions()
opt.num_threads = 3; opt.min_model_size = 8; opt.multiple_models = True
opt.ba_refine_focal_length = True; opt.ba_refine_extra_params = True
recs = pycolmap.incremental_mapping(db, os.path.join(root, 'images'), out, options=opt)
print('mapping', round(time.time() - t0, 1), 's; models', len(recs))
for k, r in recs.items():
    cam = list(r.cameras.values())[0]
    print(k, 'reg', r.num_reg_images(), 'pts', r.num_points3D(), 'mre', round(r.compute_mean_reprojection_error(), 3), 'cam', cam.model, np.round(cam.params, 4))
    names = sorted(im.name for im in r.images.values() if im.has_pose)
    print('   first/last', names[:3], names[-3:])
