# 文献リスト

- [ ] :white_check_mark:通読  **[タイトルとURLリンク](https://github.com/mapapt/convex-opt-sigproc/blob/main/references.md)** (筆頭著者姓, 発行年) :blue_book:書籍/:card_index_dividers:資料/:page_facing_up:論文
  - コメント・メモ

## 凸最適化・解法アルゴリズム

- [x] **[Convex Optimization](https://www.amazon.co.jp/dp/B00E3UR2KE)** (Boyd, 2004) :blue_book:
  - 凸最適化のバイブル。
  - 解法アルゴリズムはニュートン法に基づく内点法（特にバリア法）がメイン。
  - [著者ページ](https://web.stanford.edu/~boyd/cvxbook/)に本文pdfと講義スライド。
    さらに発展的な内容の[講義資料](https://web.stanford.edu/class/ee364b/lectures.html)もある。
- [ ] **[連続最適化アルゴリズム](https://www.amazon.co.jp/dp/4274230066)** (飯塚, 2023) :blue_book:
- [ ] **[Optimization by Vector Space Methods](https://www.amazon.co.jp/dp/047118117X)** (Luenberger, 1997) :blue_book:
- [x] **[Diagonal preconditioning for first order primal-dual algorithms in convex optimization](https://ieeexplore.ieee.org/document/6126441/)** (Pock, 2011) :page_facing_up:
- [ ] **[Proximal Algorithms](https://web.stanford.edu/~boyd/papers/prox_algs.html)** (Parikh, 2014) :page_facing_up:
- [ ] **[MOSEK Modeling Cookbook](https://docs.mosek.com/modeling-cookbook/index.html)** (Mosek ApS, 2025) :card_index_dividers:
- [ ] **[Projections onto Spectral Matrix Cones](https://arxiv.org/abs/2511.01089)** (Cederberg, 2025) :page_facing_up:
- [ ] **[Stochastic Primal Dual Hybrid Gradient Algorithm with Adaptive Step-Sizes](https://arxiv.org/abs/2301.02511)** (Chambolle, 2023) :page_facing_up:
- [ ] **[A first-order primal-dual algorithm for convex problems with applications to imaging](https://hal.science/hal-00490826)** (Chambolle, 2010) :page_facing_up:
- [ ] **[CuClarabel: GPU Acceleration for a Conic Optimization Solver](https://arxiv.org/abs/2412.19027)** (Chen, 2026) :page_facing_up:

## 凸最適化による信号処理・応用

- [x] **[Real-Time Convex Optimization in Signal Processing](https://stanford.edu/~boyd/papers/rt_cvx_sig_proc.html)** (Mattingley, 2010) :page_facing_up:
  - 非線形プリイコライザの例は、実システム（入力飽和または上下限あり）のモデリングに応用しやすい。
    入力制約を組み込むことで、その制約を満たすうちで最適な出力を求めることができる。
- [x] **[Semidefinite Relaxation of Quadratic Optimization Problems](https://ieeexplore.ieee.org/document/5447068)** (Luo, 2010) :page_facing_up:
- [ ] **[Convex Optimization-based Beamforming: From Receive to Transmit and Network Designs](https://ieeexplore.ieee.org/document/5447076)** (Gershman, 2010) :page_facing_up:
- [ ] **[Dynamic Resource Allocation in Cognitive Radio Networks: A Convex Optimization Perspective](https://arxiv.org/abs/1001.3187)** (Zhang, 2010) :page_facing_up:
- [ ] **[Parameter Estimation of Statistical Models Using Convex Optimization](https://ieeexplore.ieee.org/document/5447069)** (Jiang, 2010) :page_facing_up:
- [ ] **[L1-L2 Optimization in Signal and Image Processing](https://ieeexplore.ieee.org/abstract/document/5447114)** (Zibulevsky, 2010) :page_facing_up:
- [ ] **[Enriching the Art of FIR Filter Design via Convex Optimization](https://ieeexplore.ieee.org/abstract/document/5447080)** (Davidson, 2010) :page_facing_up:
- [ ] **[Nonsmooth Mechanics and Convex Optimization](https://www.amazon.co.jp/dp/B00OD4MTYE)** (Kanno, 2011) :blue_book:
- [ ] **[近似アルゴリズム: 離散最適化問題への効果的アプローチ](https://www.amazon.co.jp/dp/4320121775)** (浅野, 2019) :blue_book:
- [ ] **[非線形最適制御入門](https://www.amazon.co.jp/dp/4339033189)** (大塚, 2011) :blue_book:
- [x] **[モデルベース深層学習と深層展開](https://www.amazon.co.jp/dp/4627857314)** (和田山, 2023) :blue_book:

## 基礎・数学的背景

- [x] **[数学30講シリーズ 新装改版(全10巻)](https://www.amazon.co.jp/dp/4254118805)** (志賀, 2024) :blue_book:
- [x] **[工学のための関数解析](https://www.amazon.co.jp/dp/4901683624)** (山田, 2009) :blue_book:
  - バナッハ空間やヒルベルト空間など、関数解析の概念が最適化アルゴリズムの定式化に現れることがある。
    他書で挫折した工学出身者（自分）でも、本書はなんとか読み進めることができた。
