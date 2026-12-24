# Problem statement

**Task.** Given an aerial image of one solar panel table, predict the construction stage it has reached.

**Classes, in construction order.** Not Started, Auguring, Piling, Piling Cap, Rafter, Bracing, Purlin,
Module Completed.

**Label rule.** A table gets the highest stage completed across the *entire* table. One missing module with
all purlins installed means Purlin, not Module Completed. So partly finished work must not raise the stage.

**Inputs.** The current image; optionally the table mask, survey metadata and earlier observations of the
same table.

**Score.** Accuracy and macro F1 on private labels. Macro F1 weighs all eight stages equally, so rare stages
matter as much as common ones.

**Rules**
- Train, validate and select models on development data only.
- For an evaluation target, use only its image, its metadata and that table's supplied history up to the
  target survey.
- Never train or select on evaluation targets, hand-label or edit their predictions, or look for hidden labels.
- Keep the supplied data confidential. The brief allows working locally or on cloud platforms (it names Google
  Colab and Kaggle Notebooks). It forbids publicly sharing the dataset, publishing notebooks that contain it, and
  uploading it to publicly accessible repositories.

**Deliverables.** `predictions.csv`, code, and a 1-2 page report with the author's own reasoning, at least one
experiment, what failed, next steps, and a note on how AI tools were used. No dataset in the ZIP.

**Deadline.** 24 December 2026, 5:00 PM IST.
