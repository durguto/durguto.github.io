// Post index for the terminal on the site (ls, cat, open, tab completion).
import { blog } from "../lib/markdoc/frontmatter.schema";
import { readAll } from "../lib/markdoc/read";
import { listName } from "../lib/listing";

export const get = async () => {
  const posts = await readAll({ directory: "blog", frontmatterSchema: blog });
  const list = posts
    .filter((p) => p.frontmatter.draft !== true)
    .sort((a, b) => b.frontmatter.date.valueOf() - a.frontmatter.date.valueOf())
    .map(({ slug, frontmatter }) => ({
      slug,
      title: frontmatter.title,
      name: listName(frontmatter.title, frontmatter.external ? frontmatter.url : undefined),
      date: frontmatter.date.toISOString().slice(0, 10),
      url: frontmatter.external ? frontmatter.url : `/blog/${slug}`,
      external: frontmatter.external === true,
    }));
  return { body: JSON.stringify(list) };
};
