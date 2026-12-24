FIX FIRST

**Page 1**

- In the history explanation, replace “so stages that usually follow gain and unlikely ones lose” with “so the multiplier is above 1 when the conditional rate exceeds the stage’s training share and below 1 when it falls short”. Even a rare stage can get a boost.
- The counts describe runs across five folds. Replace the sentence beginning “7 Nano” with “Each fold has seven Nano and five Small models at 64×512 or 96×768. Four per fold dim the area outside the mask.”
- Surveys cannot establish that construction steps were skipped. Replace the “53 visits” bullet with “In 53 cases, consecutive surveys recorded Piling then Module Completed, with no intermediate stage observed.”

**Pages 1–2**

- The comparison cannot isolate the effect of fine-tuning. Replace “Fine-tuning gave the largest step” with “The fine-tuned pipeline showed the largest gain”. Replace “Thin steel parts are unlike everyday photos.” with “Class weighting, augmentation and flip averaging also changed.”

**Page 2**

- Earlier experiments already had scores. Replace the first two sentences under the two-photo table with “At prediction time, the two-photo models used the earlier photo and label when available. Before the first two-photo fold scored, the rule was to adopt the equal mix only if both metrics improved over the original model.”
- The supplied results lack the first two accuracy intervals. `final_eval.py` defines the bootstrap, but the regional predictions and printed bounds are absent. Replace “+8.2 points (6.3 to 10.0)” with “+8.2 points” and “+0.5 (0.1 to 1.0)” with “+0.5 points”.
- The site comparison measures prediction accuracy. Replace “Yes. Small sites borrow from the shared table.” with “Site-specific history improved accuracy. Every site borrows from the shared table.”
- Delete “The parts that separate them are only a few pixels wide.” No brace widths were measured in the supplied records.
