**I’d interview Deepak. Holding out whole regions and sticking to the two-metric rule both show good judgment.**

1. **Separate validation from submission in the network diagram (p. 1).** “12 runs × 5 folds” risks implying that validation photos entered training. Caption 90.4% “Accuracy on held-out regions (5 folds)”. Change the box to “Mean per stage” over “12 runs”. Add the caption “Each model averages probabilities from the photo and its horizontal flip. Each validation photo uses only the 12 models trained without its region, one per run. Each evaluation target uses all 60.” Label the four map sizes “96×768 example”. Add “7 Nano and 5 Small runs use 64×512 or 96×768 inputs. Four runs dim pixels outside the mask.”

2. **Define the history multiplier (p. 1).** “How much more likely” leaves out the denominator. “Close calls” implies a threshold. Replace the second sentence with “For each stage, multiply its mean image score by √[P(stage | site, previous label, survey gap) / P(stage)]. The denominator is that stage’s frequency across all training observations. Site rates are smoothed towards pooled rates. Survey gaps fall into two groups (1–7 days or other). Renormalise and pick the highest score.” Use the subline “No prior label → image only (107 targets)”. Caption the heatmap “Rows give previous stage. Counts pool sites and gaps. Colour shows row share.”

3. **Show what review could catch (p. 2).** The bar counts repeat visits separately. It cannot tell us how many mistakes a person would fix. Title it “Simulated review of 2,395 held-out observations”. Key orange as “model wrong” and blue as “model correct”. Above the segments write “Flag 479 for review” and “Accept 1,916 automatically”. Below them write “166 model errors” and “64 model errors · 96.7% accurate”. Caption it “Ranking by each photo’s highest adjusted score puts 166 of 230 errors (72%) in the lowest fifth.”

4. **Name the score comparisons (p. 1).** Label the tile “+6.2 points vs 84.2% for frozen pair + site history”. Mark the axis endpoints (78–92% accuracy, 0.75–0.89 macro F1). Replace “Fine-tuning gave the biggest gain” with “On ConvNeXt-Nano, frozen features with logistic regression scored 80.6% versus 88.8% for the full fine-tuning recipe.” The classifier and test views changed too. Rename the last row “+ site history (validation)” so “submitted” cannot suggest a private score.

5. **Correct the error panel (p. 2).** In `heat()`, compute F1 directly as `2 × diagonal / (row total + column total)`. Rounding once changes Piling from 0.91 to 0.90 and Rafter from 0.69 to 0.70. In `closeup()`, remove the faint brown diagonals from both drawings so only Bracing shows a diagonal. Change “tables” to “observations” on both arrows.

### What I saw and decided

- What did the model miss on one partly finished table?
- Why require both scores to improve before adding earlier photos?
- How did you test an AI suggestion yourself?
