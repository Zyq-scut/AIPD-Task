# 撒点函数实现题

## 题目描述

请实现一个**撒点函数**，在一个给定的 0/1 mask（二值图像）上，随机放置若干个**可旋转、随机调整大小**的矩形，要求任意两个矩形之间的**重叠面积占比不超过 k%**。

---

## 函数签名

```python
def scatter_rectangles(
    mask: np.ndarray,
    n: int,
    k: float,
    width_range: tuple[float, float] = (10, 50),
    height_range: tuple[float, float] = (10, 50),
    angle_range: tuple[float, float] = (0, 360),
    max_attempts: int = 1000,
) -> list[dict]:
    """
    在给定的 0/1 mask 上随机撒放若干可旋转矩形。

    Args:
        mask:          形状为 (H, W) 的 numpy 数组，值为 0 或 1，
                       只允许将矩形中心放置在值为 1 的区域内。
        n:             期望放置的矩形数量。
        k:             允许的最大重叠比例，范围 [0, 100]。
                       两个矩形的重叠面积 / min(面积A, 面积B) <= k/100。
        width_range:   矩形宽度的随机范围 (min_w, max_w)，单位像素。
        height_range:  矩形高度的随机范围 (min_h, max_h)，单位像素。
        angle_range:   旋转角度的随机范围 (min_deg, max_deg)，单位度。
        max_attempts:  每次尝试放置一个矩形的最大采样次数。

    Returns:
        成功放置的矩形列表，每个矩形用字典描述：
        {
            "cx": float,      # 中心点 x 坐标
            "cy": float,      # 中心点 y 坐标
            "width": float,   # 矩形宽度
            "height": float,  # 矩形高度
            "angle": float,   # 旋转角度（度），逆时针为正
        }
        若某矩形在 max_attempts 次内无法满足约束，则跳过，
        最终返回的列表长度可能小于 n。
    """
```

---

## 要求

1. **Mask 约束**：矩形的**中心点**必须落在 mask 值为 `1` 的像素上。
2. **重叠约束**：对于任意已放置的矩形对 `(A, B)`，需满足：
   ```
   overlap_area(A, B) / min(area(A), area(B)) <= k / 100
   ```
3. **随机性**：每次调用结果应具有随机性（可通过 `random_seed` 参数固定）。
4. **旋转支持**：矩形可以任意角度旋转，重叠检测需考虑旋转后的实际形状（使用 OBB，即有向包围盒）。
5. **效率**：对于 `mask` 尺寸 ≤ 1024×1024、`n` ≤ 200 的情况，函数应在合理时间内完成（建议 10s 以内）。

---

## 示例

```python
import numpy as np

# 构造一个简单的圆形 mask
H, W = 256, 256
Y, X = np.ogrid[:H, :W]
mask = ((X - W//2)**2 + (Y - H//2)**2 <= (100)**2).astype(np.uint8)

# 在 mask 内放置最多 50 个矩形，重叠不超过 20%
rects = scatter_rectangles(
    mask=mask,
    n=50,
    k=20.0,
    width_range=(15, 40),
    height_range=(10, 30),
    angle_range=(0, 180),
)

print(f"成功放置 {len(rects)} 个矩形")
for r in rects[:3]:
    print(r)
```

---

## 加分项（可选）

- [ ] 提供可视化函数，将放置结果绘制在 mask 上（使用 matplotlib 或 OpenCV）。
- [ ] 支持 `min_distance` 参数，要求矩形中心之间的距离不小于指定值。
- [ ] 使用空间索引（如 R-tree 或网格划分）加速重叠检测，支持更大的 `n`。
- [ ] 编写单元测试，覆盖边界情况（mask 全 0、k=0、k=100 等）。

---

## 提示

- 旋转矩形的多边形顶点可通过旋转矩阵计算：
  ```
  [cos θ  -sin θ] [±w/2]
  [sin θ   cos θ] [±h/2]
  ```
- 两个凸多边形的交集面积可使用 **Sutherland–Hodgman 算法**或借助 `shapely` 库计算。
- 可先用 **分离轴定理（SAT）** 快速判断是否相交，再精确计算交集面积。
