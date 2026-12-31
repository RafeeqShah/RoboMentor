"""Offline-first 3D & 2D robotics simulators for RoboMentor Studio v9."""
import heapq
import numpy as np


def simulate_pid(kp=2.2, ki=0.6, kd=0.35, setpoint=1.0, dt=0.02, steps=250):
    t = np.arange(steps) * dt
    y = np.zeros(steps)
    v = 0.0
    integral = 0.0
    prev_err = setpoint
    for i in range(1, steps):
        err = setpoint - y[i - 1]
        integral += err * dt
        deriv = (err - prev_err) / dt
        u = kp * err + ki * integral + kd * deriv
        acc = u - 1.2 * v - 0.8 * y[i - 1]
        v += acc * dt
        y[i] = y[i - 1] + v * dt
        prev_err = err
    overshoot = max(0.0, (np.max(y) - setpoint) / max(setpoint, 1e-6) * 100.0)
    steady_err = abs(setpoint - y[-1])
    return t, y, overshoot, steady_err


def pid_plain_english(overshoot: float, steady_err: float) -> str:
    tips = []
    if overshoot > 20:
        tips.append("Too bouncy/overshooting — raise **Kd** to act like a brake, or lower **Kp** slightly.")
    elif overshoot < 2:
        tips.append("Very smooth approach with almost zero bounce.")
    else:
        tips.append("Healthy responsiveness with controlled overshoot.")
    if steady_err > 0.08:
        tips.append("It stops short of the target — raise **Ki** a little to push out the remaining gap.")
    else:
        tips.append("Reaches the target accurately.")
    return " ".join(tips)


def forward_kinematics_3dof(l1=0.6, l2=1.0, l3=0.8, base_deg=30.0, shoulder_deg=45.0, elbow_deg=-35.0):
    """3-DOF articulated arm (rotating base + shoulder + elbow) in 3D space."""
    b = np.deg2rad(base_deg)
    s = np.deg2rad(shoulder_deg)
    e = np.deg2rad(elbow_deg)

    # Joint positions in (x, y, z)
    p0 = np.array([0.0, 0.0, 0.0])
    p1 = np.array([0.0, 0.0, l1])

    r2 = l2 * np.cos(s)
    z2 = l1 + l2 * np.sin(s)
    p2 = np.array([r2 * np.cos(b), r2 * np.sin(b), z2])

    r3 = r2 + l3 * np.cos(s + e)
    z3 = z2 + l3 * np.sin(s + e)
    p3 = np.array([r3 * np.cos(b), r3 * np.sin(b), z3])

    max_reach = l2 + l3
    dist_from_shoulder = float(np.linalg.norm(p3 - p1))
    reach_ratio = dist_from_shoulder / max_reach
    return (
        [p0[0], p1[0], p2[0], p3[0]],
        [p0[1], p1[1], p2[1], p3[1]],
        [p0[2], p1[2], p2[2], p3[2]],
        tuple(p3),
        reach_ratio,
    )


def astar_grid(grid, start, goal):
    rows, cols = len(grid), len(grid[0])

    def h(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    pq = [(h(start, goal), 0, start)]
    came_from = {}
    g_score = {start: 0}
    while pq:
        _, g, cur = heapq.heappop(pq)
        if cur == goal:
            path = [cur]
            while cur in came_from:
                cur = came_from[cur]
                path.append(cur)
            return path[::-1]
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = cur[0] + dr, cur[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                nxt = (nr, nc)
                ng = g + 1
                if ng < g_score.get(nxt, 1e9):
                    g_score[nxt] = ng
                    came_from[nxt] = cur
                    heapq.heappush(pq, (ng + h(nxt, goal), ng, nxt))
    return []
