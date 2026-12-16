import { createCn } from "cn/config"

// Our type sizes (global.css) must merge as font sizes, or cn drops them next to a text color.
export const cn = createCn({
  extend: {
    classGroups: {
      "font-size": [{ text: ["display", "section", "title", "mark", "body", "small"] }],
    },
  },
})
