# Where did the three viewers come from?

GitHub Observatory preserves evidence about repositories, their measured contents, changes and recorded audience activity. In this design a point at three on the viewers chart means three unique views reported for one repository on one UTC day. The example uses invented observations. The proposed reading tools and checks describe the target design.

1. Find the edition behind a figure.
2. Reproduce one daily value without the picture.
3. Use a profile to look further and recognize the limits of disclosure.

## 1. Which report are you reading?

**1.1.** Start with the released report, its panel name and the exact position you want to explain. An **edition** identifies the archive and descriptions used, the reader and its rules, the group assignments and the settings for the chart. The report also identifies the instant used to choose the dates. The archive keeps [measurements and their limits](../../02-What/01-Observatory-boundary/01-Observatory-purpose-and-evidence-products.md#2-four-products-of-an-observation). An answer such as “the busiest project” depends on a selection and a calculation made when reading.

**1.2.** Suppose a report through 14 January 2027 shows a gap on 1 January. An amendment supplies evidence for the 1st. A second report through the **same date** can now show three. To find what was available before the amendment, check the [issue accessible to that audience at that time](../../03-How/07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading). For the revised answer use the [new reading and release](../../03-How/09-Dashboard-delivery/09-Release-identity-and-competing-updates.md#1-identify-the-edition). A current image alone cannot establish what someone received.

## 2. Three unique views on one day

**2.1.** In this example the release permits the designated Tabularium subject. Look for `tabularium-viewers`. Its [stable repository identifier](../../02-What/07-Dashboard-claims/06-Daily-viewers-and-corrected-dates.md#1-one-subject) selects one subject even after a rename. Read the number for **1 January 2027**. In the proposed [text lookup beside the chart](../../03-How/09-Dashboard-delivery/08-Preview-and-numerical-reading.md#2-supply-a-keyboard-route), check the matching edition and reader first. If you have those permitted inputs, use that issue's numerical lookup and select the date. If you have only an image, ask for the authorized reading. Leave an unverifiable number open.

**2.2.** With a last included date of 14 January, the daily series runs from 15 July 2026 through 14 January 2027. Count 15 July as day one. The 171st position is 1 January. Follow the [daily pair for that subject](../../03-How/09-Dashboard-delivery/06-Daily-viewers-and-late-corrections.md#1-choose-a-subject-and-a-bucket) in the amended edition. Its complete evidence gives four views and three unique views. The field `unique_views` supplies **3**. Neither quantity identifies people. A second daily three could represent the same counted units or entirely different ones. Even assuming comparable identities and no other constraint, the combined distinct count could be anywhere from three to six.

**2.3.** Test the [dates behind a summary](../../03-How/09-Dashboard-delivery/06-Daily-viewers-and-late-corrections.md#2-build-the-line-from-dates). Imagine three on 1 January, zero on 4 January and gaps on every other date. The caption reports two complete dates out of 184 and a last value of zero on 4 January. Put the three on 2 January by mistake. Both captions still agree and both pictures have two isolated points. Checking the value **at the requested date** exposes the error.

## 3. What else can a repository profile explain?

**3.1.** Use a [repository profile](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#1-one-profile-several-observations) to ask about that same identifier. It brings together descriptions, measured state, Git activity, daily Traffic and permitted lists from the archive. Keep the date, source and coverage of each answer. The [offline reader](../../03-How/07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#3-combine-without-transferring-evidence) uses `query` for amounts and `read_items` for a permitted list. Look for a status, the exact value or a qualified subtotal and the contributing scopes. A scope identifies one unit of the question, such as a repository on a date. A profile containing both three unique views and ten visited paths cannot associate a visitor with a path.

**3.2.** A reader can ask which evidence supports a result. An operator can investigate a missing observation within the operator's authority. A verifier needs permission to examine the corresponding evidence. Some details must stay protected even in an explanation. If an audience knows that three disjoint contributions total 17, giving 12 for the first two reveals five for the third. The [release check](../../03-How/01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) covers related answers, downloads and hidden rows too. A new interactive site or public data interface needs a [separate decision](../../02-What/07-Dashboard-claims/08-Readable-values-and-release-identity.md#4-other-delivery-surfaces).
