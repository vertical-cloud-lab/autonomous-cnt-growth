"""Charger dimensions from MiR's docked render (charging.png), using the cameras calibrated on the MiR250
(validation.json: docked_render_two_robot_models, our CAD and DFKI's mesh). Robot frame: +x forward (toward the
wall), +y left, z up; the camera is on the robot's left. Points read from a 2.2x zoom: the left foot's front-bottom
corner on the floor (251, 629); the end face's front edge top (221, 315) and bottom (221, 611); the end face's back
edge at the wall (bracket strip's outer edge) at x_img 87 (top 323.6, bottom 611)."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/an16'); import fitlib as F
v = json.load(open('/tmp/wt16/cad/library/mobile-industrial-robots/recon/validation.json'))
W, H = 1675, 808
out = {}
for name in ('cad', 'dfki'):
    p = v['docked_render_two_robot_models'][name]['p']
    for fscale in (0.9, 1.0, 1.1):     # the along-robot scale is weak in this render: perturb f with distance refit ignored (bracket)
        pp = list(p); pp[7] = p[7] * fscale; pp[2] = p[2] * fscale   # same image size of the robot to first order
        cam = F.Cam.from_params(pp, W, H)
        foot = cam.hit_plane(np.array([251.0, 629.0]), np.array([0, 0, 0.0]), np.array([0, 0, 1.0]))
        xfront = foot[0]                                        # foot flush with the body's front face
        top = cam.hit_plane(np.array([221.0, 315.0]), np.array([xfront, 0, 0]), np.array([1.0, 0, 0]))
        bot = cam.hit_plane(np.array([221.0, 611.0]), np.array([xfront, 0, 0]), np.array([1.0, 0, 0]))
        yend = top[1]
        wall_t = cam.hit_plane(np.array([87.0, 323.6]), np.array([0, yend, 0]), np.array([0, 1.0, 0]))
        wall_b = cam.hit_plane(np.array([87.0, 611.0]), np.array([0, yend, 0]), np.array([0, 1.0, 0]))
        wall = 0.5 * (wall_t[0] + wall_b[0])
        r = dict(foot_floor=[round(float(foot[0]), 1), round(float(foot[1]), 1)], end_face_y=round(float(yend), 1), height=round(float(top[2]), 1),
                 body_bottom_z=round(float(bot[2]), 1), wall_x=round(float(wall), 1), body_depth=round(float(wall - xfront), 1),
                 robot_front_to_wall=round(float(wall - 400.0), 1), robot_center_to_wall=round(float(wall), 1))
        out[f'{name} f x{fscale}'] = r
        print(f'{name:4s} f x{fscale}: height {r["height"]:6.1f}  bottom {r["body_bottom_z"]:5.1f}  end face y {r["end_face_y"]:6.1f}  wall x {r["wall_x"]:6.1f}  body depth {r["body_depth"]:6.1f}  foot {r["foot_floor"]}')
json.dump(out, open('/tmp/an16/chg/dock_measure.json', 'w'), indent=1)
