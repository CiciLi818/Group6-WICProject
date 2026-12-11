# Bloom design

## Direction
A quiet, welcoming tracker for college students and young adults, including people with irregular cycles or using birth control. The interface emphasizes recorded observations without assuming a regular cycle.

## Visual system
- Brand: bloom, with a simple typographic flower mark.
- Primary plum: #603b60; dark text: #352938.
- Rose surface: #f4e4e8; canvas: #fcfafc; border: #e4dce4.
- Georgia headlines; Arial body text. System fonts avoid outside requests.
- Rounded 16–20 px cards, pill-shaped symptom controls, generous spacing.
- Strong focus indicators; text labels accompany period colors and logged markers.

## Screens
1. Registration / login: two-column welcome panel on desktop, stacked on mobile.
2. Home: daily action, monthly recorded counts, links to Calendar and Trends.
3. Check-in: date, flow chips, optional scores, symptom chips, notes and save/delete.
4. Calendar: seven-column month grid, legend, selected-date detail, add/edit.
5. Trends: date filter, pain line/dot plot, symptom bars, plain-language summaries and data table.
6. Settings: account explanation and explicit data/account deletion controls.

## Responsive behavior
At 650 px and below, columns stack, the decorative flower is hidden and the calendar keeps seven compact columns. At narrow sizes the pain plot scrolls inside its container to preserve readable dates and scores. Navigation remains in normal document flow. Tested calendar at 390 px with no page overflow.

## Writing
Describe recorded data only. Say “headache was recorded on 4 of 7 logged days,” not “your cycle caused headaches.” Blank pain means not recorded. Empty symptom selections do not prove no symptoms occurred. No predicted period dates.
