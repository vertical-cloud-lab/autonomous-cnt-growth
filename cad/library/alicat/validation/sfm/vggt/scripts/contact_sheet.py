import json, cv2, numpy as np, sys
k = json.load(open('/tmp/sfm/keyframes.json'))
tw, th = 240, 135
per = 88
for s in range(0, len(k), per):
    sub = k[s:s+per]
    cols = 8; rows = (len(sub)+cols-1)//cols
    sheet = np.zeros((rows*th, cols*tw, 3), np.uint8)
    for i, e in enumerate(sub):
        im = cv2.imread(e['file']); im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{e['t']:.1f} #{e['idx']}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,255), 1, cv2.LINE_AA)
        r, c = divmod(i, cols); sheet[r*th:(r+1)*th, c*tw:(c+1)*tw] = im
    cv2.imwrite(f'/tmp/vggt/sheets/keyframes_frames_{s//per}.png', sheet)
print('done')
