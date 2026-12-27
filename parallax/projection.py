"""Dual-view voxel reconstruction and instanced rendering."""
from pathlib import Path
from scipy.optimize import linear_sum_assignment
import numpy as np
from PIL import Image
import glfw as g
from OpenGL import GL as gl
from OpenGL.GL.shaders import compileProgram, compileShader

def project(volume):
    # ③ 沿视线只要遇到一个体素，这个像素就亮。
    return volume.any(axis=2), volume.any(axis=1)


def cover(cost):
    """最少配对中总代价最低的一组。输入为非空的完整配对表。"""
    if cost.shape[0] < cost.shape[1]:
        z, x = cover(cost.T)
        return x, z
    # x 较多，每个 x 恰选一次。先选各自最便宜的 z。
    x = np.arange(len(cost))
    z = cost.argmin(axis=1)
    # 每个 z 还需要一个不同的 x 作保证。改配的代价是相对原选项的增量。
    extra = cost - cost[x, z][:, None]
    rows, cols = linear_sum_assignment(extra)
    z[rows] = cols
    return x, z


def compose(front, side, mode, seed=42, gap=3.0):
    h, w = front.shape
    depth = side.shape[1]
    if not np.array_equal(front.any(1), side.any(1)):
        raise ValueError("两个投影的非空行必须相同")
    result = np.zeros((h, w, depth), dtype=bool)
    rng = np.random.default_rng(seed)
    for y in range(h):
        xs = np.flatnonzero(front[y])
        zs = np.flatnonzero(side[y])
        if not len(xs):
            continue
        # 相机方位角 -45°、仰角 0°，屏幕向右向量为 (1,1,0)/√2。
        u = (xs[:, None] + zs[None, :] - (w + depth - 2)/2) / np.sqrt(2)
        t = (y + .5) / h
        noise = rng.random(u.shape)
        if mode == "scatter":
            cost = noise
        elif mode == "hourglass":
            curve = 0.0
            cost = (u - curve)**2 + 2*noise
        elif mode == "rift":
            crack = 0
            cost = 100 * np.maximum(0, gap - abs(u - crack))**2 + noise
        else:
            raise ValueError(mode)
        i, j = cover(cost)
        result[y, xs[i], zs[j]] = True
    return result


def sculpture():
    folder = Path(__file__).resolve().parents[1] / "assets/masks"
    masks = []
    for name in ("front", "side"):
        with Image.open(folder / f"{name}.png") as im:
            masks.append(np.asarray(im.convert("L")) >= 128)
    if masks[0].shape != masks[1].shape or not masks[0].any():
        raise ValueError("需要两张等尺寸、非空的掩膜")
    volume = compose(*masks, "rift", gap=4)
    assert all(np.array_equal(a,b) for a,b in zip(project(volume), masks))
    # 数组行向下，世界坐标 Y 向上。Z 朝向屏幕外，侧面文字从左向右。
    y, x, z = np.nonzero(volume)
    h, w = masks[0].shape
    centers = np.column_stack((x+.5-w/2, h/2-y-.5, w/2-z-.5))
    return masks, centers.astype("f4")


def upload(centers):
    vao = gl.glGenVertexArrays(1)
    gl.glBindVertexArray(vao)
    # 六面各两个三角形。第 0 个属性每顶点更新，第 1 个每实例更新。
    cube = []
    for axis in range(3):
        n, u, v = np.roll(np.eye(3), axis, axis=1)
        for sign in (-1, 1):
            for a,b in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
                cube.append((sign*n+a*u+b*v)*.5)
    for slot, data in enumerate((np.array(cube, dtype="f4"), centers)):
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, gl.glGenBuffers(1))
        gl.glBufferData(gl.GL_ARRAY_BUFFER, data.nbytes, data, gl.GL_STATIC_DRAW)
        gl.glEnableVertexAttribArray(slot)
        gl.glVertexAttribPointer(slot, 3, gl.GL_FLOAT, False, 0, None)
        gl.glVertexAttribDivisor(slot, slot)
    return vao


