"""Stellt Figur + Stab aus dem Vorschaubild frei (GrabCut). Braucht OpenCV (HighlightCutter/.venv)"""
import numpy as np, cv2
a = cv2.imread("vorschaubild.png")[:, :, :3].copy(); s = 1672 / a.shape[1]
P = lambda l: (np.array(l) / s).astype(np.int32)
aussen = P([(0,560),(20,470),(90,420),(128,400),(140,350),(240,315),(340,325),(395,380),(400,430),(385,480),(425,470),(425,390),(450,320),(540,280),(620,300),(665,400),(655,500),(600,545),(530,560),(490,600),(470,670),(400,670),(370,625),(340,640),(310,690),(385,770),(370,870),(230,880),(190,790),(20,790),(10,680),(90,630),(100,590),(20,590)])
innen = P([(50,540),(110,470),(200,480),(160,400),(250,350),(340,360),(370,410),(350,500),(420,530),(470,510),(450,400),(480,340),(550,310),(610,330),(640,410),(620,490),(560,525),(500,520),(430,640),(390,620),(320,590),(290,650),(200,620),(130,610),(120,560),(60,570)])
m = np.full(a.shape[:2], cv2.GC_BGD, np.uint8)
cv2.fillPoly(m, [aussen], cv2.GC_PR_FGD); cv2.fillPoly(m, [innen], cv2.GC_FGD)
cv2.grabCut(a, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
f = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
n, l, st, _ = cv2.connectedComponentsWithStats(f); f = np.where(l == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
f = cv2.GaussianBlur(cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((5, 5))), (0, 0), 1.2)
cv2.imwrite("figur.png", np.dstack([a, f]))
k = f[..., None] / 255; cv2.imwrite("test_figur.png", (a * k + np.array((255, 0, 255)) * (1 - k))[int(250 / s):, :int(700 / s)])
