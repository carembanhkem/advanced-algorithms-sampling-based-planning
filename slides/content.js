// Slide list = Tan's part followed by Hong's part. Owner: Tan.
// Edit the slides in content_tan.js (slides 1–25) or content_hong.js (slides 26–60), not here.
// kinds: title, section, figure, figure-wide, cards, stats, code, formula, table, compare, chart, result,
//        setup, demo, conclusion, refs            (see build_deck.js)

module.exports = [...require("./content_tan.js"), ...require("./content_hong.js")];
