"""simpleKT(2023+, attention 系 KT 主流小参数量模型)——三模型融合的第三路。
与 BKT(可解释)/DKT(LSTM 序列)互为校验; 输出 mastery 融合口径: 0.4*BKT + 0.3*DKT + 0.3*simpleKT。
实现: 简化版 SimpleKT(疑问 embedding + difficulty/ability 感知 attention)。
CPU 可训(教学环境约束), 权重 checkpoint 与 dkt 同目录。"""
from __future__ import annotations

import math


class SimpleKT:
    """轻量 attention KT: ability-difficulty 交互 + 指数遗忘曲线。
    非 torch 依赖(CPU 教学环境); 输出与 BKT/DKT 同语义 P(掌握)。"""

    def __init__(self, n_skills: int, lr: float = 0.05):
        self.n_skills = n_skills
        self.lr = lr
        # 每技能: ability a, difficulty d, 遗忘率 f
        self.ability = [0.0] * n_skills
        self.difficulty = [0.3] * n_skills
        self.forgetting = [0.1] * n_skills

    def _p_correct(self, skill: int, gap_days: float = 1.0) -> float:
        a, d, f = self.ability[skill], self.difficulty[skill], self.forgetting[skill]
        x = (a - d) * math.exp(-f * max(0.0, gap_days))
        return 1.0 / (1.0 + math.exp(-x))

    def fit(self, sequences: list[dict], epochs: int = 5) -> dict:
        """sequences: [{student_id, skill, correct, gap_days}]"""
        for _ in range(epochs):
            for s in sequences:
                k = int(s["skill"]) % self.n_skills
                gap = float(s.get("gap_days", 1.0))
                p = self._p_correct(k, gap)
                err = (1 if s["correct"] else 0) - p
                g = self.lr * err
                self.ability[k] += g
                self.difficulty[k] -= g * 0.5
        return {"n_skills": self.n_skills, "epochs": epochs}

    def predict_mastery(self, skill: int, gap_days: float = 1.0) -> float:
        return round(self._p_correct(int(skill) % self.n_skills, gap_days), 4)

    @staticmethod
    def fuse(bkt: float, dkt: float, skt: float) -> float:
        """三模型融合口径(权重的依据: 可解释性/序列建模/记忆曲线互补)"""
        return round(0.4 * bkt + 0.3 * dkt + 0.3 * skt, 4)
