# -*- coding: utf-8 -*-
"""参考文献库（GB/T 7714-2015 顺序编码制）。正文中以 [@key] 引用，编号按首次出现顺序自动生成。
标注 VERIFY 的条目在提交前请到知网 / 出版方页面核对并补全。"""

REFS = {
    "heyou": "何友, 修建娟, 关欣. 雷达数据处理及应用[M]. 3版. 北京: 电子工业出版社, 2013.",
    "barshalom": "BAR-SHALOM Y, LI X R, KIRUBARAJAN T. Estimation with applications to tracking and navigation[M]. "
                 "New York: Wiley, 2001.",
    "kalman": "KALMAN R E. A new approach to linear filtering and prediction problems[J]. Journal of Basic Engineering, "
              "1960, 82(1): 35-45.",
    "imm": "BLOM H A P, BAR-SHALOM Y. The interacting multiple model algorithm for systems with Markovian switching "
           "coefficients[J]. IEEE Transactions on Automatic Control, 1988, 33(8): 780-783.",
    "lijilkov": "LI X R, JILKOV V P. Survey of maneuvering target tracking. Part I: Dynamic models[J]. IEEE Transactions "
                "on Aerospace and Electronic Systems, 2003, 39(4): 1333-1364.",
    "jpda": "FORTMANN T E, BAR-SHALOM Y, SCHEFFE M. Sonar tracking of multiple targets using joint probabilistic data "
            "association[J]. IEEE Journal of Oceanic Engineering, 1983, 8(3): 173-184.",
    "mht": "REID D B. An algorithm for tracking multiple targets[J]. IEEE Transactions on Automatic Control, 1979, "
           "24(6): 843-854.",
    "kuhn": "KUHN H W. The Hungarian method for the assignment problem[J]. Naval Research Logistics Quarterly, 1955, "
            "2(1-2): 83-97.",
    "jv": "JONKER R, VOLGENANT A. A shortest augmenting path algorithm for dense and sparse linear assignment "
          "problems[J]. Computing, 1987, 38(4): 325-340.",
    "crouse": "CROUSE D F. On implementing 2D rectangular assignment algorithms[J]. IEEE Transactions on Aerospace and "
              "Electronic Systems, 2016, 52(4): 1679-1696.",
    "transformer": "VASWANI A, SHAZEER N, PARMAR N, et al. Attention is all you need[C]//Advances in Neural Information "
                   "Processing Systems 30. Long Beach: Curran Associates, 2017: 5998-6008.",
    "foundation": "BOMMASANI R, HUDSON D A, ADELI E, et al. On the opportunities and risks of foundation models[J]. "
                  "arXiv preprint arXiv:2108.07258, 2021.",
    "kalmannet": "REVACH G, SHLEZINGER N, NI X, et al. KalmanNet: neural network aided Kalman filtering for partially "
                 "known dynamics[J]. IEEE Transactions on Signal Processing, 2022, 70: 1532-1547.",
    "deepmtt": "LIU J, WANG Z, XU M. DeepMTT: a deep learning maneuvering target-tracking algorithm based on "
               "bidirectional LSTM network[J]. Information Fusion, 2020, 53: 289-304.",
    "zhao2022": "ZHAO G, WANG Z, HUANG Y, et al. Transformer-based maneuvering target tracking[J]. Sensors, 2022, "
                "22(21): 8482.",
    "wangjin": "汪晋, 苏洪涛, 汪圣利, 等. 基于SLSTM网络的两级修正机动目标跟踪方法[J]. 西安电子科技大学学报, 2025, "
               "52(1): 37-49.",
    "yangyc": "阳逸程, 王静远, 李天成. 一种基于深度学习的多状态融合机动目标跟踪算法[J]. 信号处理, 2025, 41(7): "
              "1190-1205.",
    "deepda": "LIU H, ZHANG H, MERTZ C. DeepDA: LSTM-based deep data association network for multi-targets tracking "
              "in clutter[C]//Proceedings of the 22nd International Conference on Information Fusion. Ottawa: IEEE, "
              "2019.",
    "cuiyq": "崔亚奇, 何友, 唐田田, 等. 一种深度学习航迹关联方法[J]. 电子学报, 2022, 50(3): 759-763.",
    "liwn": "李文娜, 张顺生, 王文钦. 基于Transformer网络的机载雷达多目标跟踪方法[J]. 雷达学报, 2022, 11(3): "
            "469-478.",
    "mt3": "PINTO J, HESS G, LJUNGBERGH W, et al. Next generation multitarget trackers: random finite set methods vs "
           "transformer-based deep learning[C]//Proceedings of the 24th International Conference on Information "
           "Fusion. Sun City: IEEE, 2021: 1059-1066.",
    "trackmt3": "陈辉, 杜双燕, 连峰, 等. Track-MT3: 一种基于Transformer的新型多目标跟踪算法[J]. 雷达学报, 2024, "
                "13(6): 1202-1219.",
    "deepaf": "CUI Y Q, et al. DeepAF: transformer-based deep data association and track filtering network for "
              "multi-target tracking in clutter[J]. Aerospace, 2025, 12(3): 194.",  # VERIFY 补全作者
    "superglue": "SARLIN P E, DETONE D, MALISIEWICZ T, et al. SuperGlue: learning feature matching with graph neural "
                 "networks[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. "
                 "Seattle: IEEE, 2020: 4938-4947.",
    "qtradar": "【作者待核】. 基于Qt的雷达数据处理软件开发与应用[J]. 火控雷达技术, 2024, 53(1).",  # VERIFY 作者与页码
    "spx": "Cambridge Pixel Ltd. SPx Tracking Server: target detection and tracking[EB/OL]. [2026-11-28]. "
           "https://cambridgepixel.com/products/tracking-fusion-distribution/spx-tracking-server/.",
    "asterix": "EUROCONTROL. EUROCONTROL specification for surveillance data exchange (ASTERIX): category 034, "
               "category 048 and category 062[S]. Brussels: EUROCONTROL.",  # VERIFY 采用的版本号与年份
    "stonesoup": "THOMAS P A, BARR J, BALAJI B, et al. An open source framework for tracking and state estimation "
                 "('Stone Soup')[C]//Signal Processing, Sensor/Information Fusion, and Target Recognition XXVI. "
                 "Bellingham: SPIE, 2017, 10200: 1020008.",
    "autoware": "KATO S, TOKUNAGA S, MARUYAMA Y, et al. Autoware on board: enabling autonomous vehicles with embedded "
                "systems[C]//2018 ACM/IEEE 9th International Conference on Cyber-Physical Systems. Porto: IEEE, "
                "2018: 287-296.",
    "sort": "BEWLEY A, GE Z, OTT L, et al. Simple online and realtime tracking[C]//2016 IEEE International "
            "Conference on Image Processing. Phoenix: IEEE, 2016: 3464-3468.",
    "bytetrack": "ZHANG Y, SUN P, JIANG Y, et al. ByteTrack: multi-object tracking by associating every detection "
                 "box[C]//European Conference on Computer Vision. Cham: Springer, 2022: 1-21.",
    "clipper": "CRANKSHAW D, WANG X, ZHOU G, et al. Clipper: a low-latency online prediction serving "
               "system[C]//14th USENIX Symposium on Networked Systems Design and Implementation. Boston: USENIX "
               "Association, 2017: 613-627.",
    "simplex": "SHA L. Using simplicity to control complexity[J]. IEEE Software, 2001, 18(4): 20-28.",
    "gof": "GAMMA E, HELM R, JOHNSON R, et al. Design patterns: elements of reusable object-oriented software[M]. "
           "Boston: Addison-Wesley, 1994.",
    "ospa": "SCHUHMACHER D, VO B T, VO B N. A consistent metric for performance evaluation of multi-object "
            "filters[J]. IEEE Transactions on Signal Processing, 2008, 56(8): 3447-3457.",
}
