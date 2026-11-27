# EARLY-ACT KP26: open, preregistered early warning of food price spikes worldwide
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: MIT
"""A small multi-quantile neural network in plain NumPy (no GPU, no heavy framework, fully deterministic).

Two hidden layers (ReLU), one output per quantile, trained with the pinball (quantile) loss and Adam,
with early stopping on the most recent 10% of the training rows (by time). Plain NumPy keeps it free,
transparent and byte-reproducible on any laptop.
"""
from __future__ import annotations

import numpy as np


class QuantileMLP:
    def __init__(self, quantiles, hidden=(64, 32), epochs=60, batch_size=512, learning_rate=0.002,
                 weight_decay=1e-4, patience=8, seed=0):
        self.q = np.asarray(quantiles, dtype=float)
        self.hidden = tuple(hidden)
        self.epochs, self.bs, self.lr, self.wd, self.patience = epochs, batch_size, learning_rate, weight_decay, patience
        self.seed = seed

    def _init(self, d_in, rng):
        sizes = [d_in, *self.hidden, len(self.q)]
        self.W = [rng.normal(0, np.sqrt(2.0 / a), (a, b)) for a, b in zip(sizes[:-1], sizes[1:])]
        self.b = [np.zeros(b) for b in sizes[1:]]
        self.b[-1] = np.quantile(self._y_fit, self.q) if len(self._y_fit) else np.zeros(len(self.q))

    def _forward(self, X):
        acts = [X]
        h = X
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            h = h @ W + b
            if i < len(self.W) - 1:
                h = np.maximum(h, 0)
            acts.append(h)
        return acts

    def _loss_grad(self, pred, y):
        e = y[:, None] - pred
        loss = np.mean(np.maximum(self.q * e, (self.q - 1) * e))
        g = -np.where(e >= 0, self.q, self.q - 1) / (pred.shape[0] * pred.shape[1])
        return loss, g

    def fit(self, X, y):
        rng = np.random.default_rng(self.seed)
        X = np.asarray(X, float)
        y = np.asarray(y, float)
        n = len(y)
        n_val = max(1, int(0.1 * n))
        Xtr, ytr, Xva, yva = X[: n - n_val], y[: n - n_val], X[n - n_val:], y[n - n_val:]
        self._y_fit = ytr
        self._init(X.shape[1], rng)
        m = [np.zeros_like(p) for p in self.W + self.b]
        v = [np.zeros_like(p) for p in self.W + self.b]
        step, best, best_params, bad = 0, np.inf, None, 0
        b1, b2, eps = 0.9, 0.999, 1e-8
        for _ in range(self.epochs):
            order = rng.permutation(len(ytr))
            for s in range(0, len(order), self.bs):
                idx = order[s:s + self.bs]
                acts = self._forward(Xtr[idx])
                _, g = self._loss_grad(acts[-1], ytr[idx])
                grads_W, grads_b = [None] * len(self.W), [None] * len(self.b)
                for i in range(len(self.W) - 1, -1, -1):
                    grads_W[i] = acts[i].T @ g + self.wd * self.W[i]
                    grads_b[i] = g.sum(axis=0)
                    if i > 0:
                        g = (g @ self.W[i].T) * (acts[i] > 0)
                step += 1
                params = self.W + self.b
                grads = grads_W + grads_b
                for j, (p, gr) in enumerate(zip(params, grads)):
                    m[j] = b1 * m[j] + (1 - b1) * gr
                    v[j] = b2 * v[j] + (1 - b2) * gr * gr
                    mh = m[j] / (1 - b1 ** step)
                    vh = v[j] / (1 - b2 ** step)
                    p -= self.lr * mh / (np.sqrt(vh) + eps)
            val_loss, _ = self._loss_grad(self._forward(Xva)[-1], yva)
            if val_loss < best - 1e-6:
                best, bad = val_loss, 0
                best_params = ([w.copy() for w in self.W], [b.copy() for b in self.b])
            else:
                bad += 1
                if bad >= self.patience:
                    break
        if best_params is not None:
            self.W, self.b = best_params
        self.best_val_loss = float(best)
        return self

    def predict(self, X):
        return self._forward(np.asarray(X, float))[-1]
