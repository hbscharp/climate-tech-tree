# Polymorphic Software — what actually rewrites itself?

**Review: 14 December 2026 · Poly · Large neural networks realized; mechanism differs**

The [Datalinks account](../../alpha-centauri-wiki-scraper/output/Polymorphic_Software.md) describes programs rewriting themselves as data arrives. The short description calls them the first massive neural nets. Industrial Base and Information Networks lead here, then to Optical Computers and Advanced Subatomic Theory (`alpha.txt`, 263, 273, 323).

## What changed?

- **1998:** [LeCun and colleagues](https://doi.org/10.1109/5.726791) described neural networks for document recognition, including commercial check reading. Useful learning systems weren't confined to games or theoretical mathematics even at release.
- **2017:** [The Transformer](https://arxiv.org/abs/1706.03762) offered a highly parallel approach to learning relationships in sequences.
- **2020:** [GPT-3](https://arxiv.org/abs/2005.14165) reached 175 billion parameters. It could respond to examples in a prompt without changing those weights. Scale and continuous self-modification are different capabilities.

**Verdict:** Neural networks are commercially deployed. Training typically adjusts numerical parameters under a learning rule, not the program's source code. Many deployed models remain fixed between releases. Automatic updating can become a liability when sensors drift or extremes fall outside historical experience.

## Earth 2100: Adaptive grid forecasting

Require **metering + historical weather records**. Utilities predict neighborhood electricity demand during heat waves. Compare against a simple temperature-based forecast on **unseen extreme days**. Track peak error in MW, backup generation actually avoided and electricity used for training and inference. Finer readings improve visibility but reveal household routines; aggregation sacrifices detail for privacy.

| Scenario year | Decision, not forecast |
|---|---|
| 2035 | Add smart meters or improve the existing weather baseline? |
| 2050 | Retrain after rapid heat-pump adoption or keep a validated model through winter? |
| 2100 | When a record heat wave exceeds the training range, increase reserves or trust the model? |
