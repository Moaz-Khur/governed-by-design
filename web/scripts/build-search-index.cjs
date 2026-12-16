#!/usr/bin/env node
/**
 * Build search index for Fuse.js from content files.
 */

const fs = require('fs');
const path = require('path');
const matter = require('gray-matter');

const contentDir = path.join(__dirname, '..', 'content');
const outputFile = path.join(__dirname, '..', 'public', 'search-index.json');

function extractTextFromMarkdown(content) {
  // Remove code blocks
  content = content.replace(/```[\s\S]*?```/g, '');

  // Remove frontmatter
  content = content.replace(/^---[\s\S]*?---/m, '');

  // Remove markdown formatting
  content = content.replace(/#{1,6}\s+/g, '');
  content = content.replace(/\*\*([^*]+)\*\*/g, '$1');
  content = content.replace(/\*([^*]+)\*/g, '$1');
  content = content.replace(/`([^`]+)`/g, '$1');
  content = content.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1');

  // Remove component syntax
  content = content.replace(/::[\w-]+\{[^}]*\}/g, '');
  content = content.replace(/::/g, '');

  // Clean up whitespace
  content = content.replace(/\s+/g, ' ').trim();

  return content;
}

function processBook(bookDir, book) {
  const entries = [];

  if (!fs.existsSync(bookDir)) {
    console.log(`  Directory ${bookDir} does not exist, skipping.`);
    return entries;
  }

  const files = fs.readdirSync(bookDir).filter(f => f.endsWith('.md'));

  for (const file of files) {
    const filePath = path.join(bookDir, file);
    const content = fs.readFileSync(filePath, 'utf-8');

    try {
      const { data: frontmatter, content: body } = matter(content);

      const entry = {
        path: `/book-${book}/${file.replace('.md', '')}`,
        title: frontmatter.title || file.replace('.md', ''),
        book: book,
        chapter: frontmatter.chapter || 0,
        description: frontmatter.description || '',
        content: extractTextFromMarkdown(body).substring(0, 1000), // Limit content size
      };

      entries.push(entry);
      console.log(`  Added: ${entry.title}`);
    } catch (error) {
      console.error(`  Error processing ${file}:`, error.message);
    }
  }

  return entries;
}

function main() {
  console.log('Building search index...');
  console.log('');

  const index = [];

  for (const book of ['a', 'b', 'c']) {
    console.log(`Processing Book ${book.toUpperCase()}...`);
    const bookDir = path.join(contentDir, `book-${book}`);
    const entries = processBook(bookDir, book);
    index.push(...entries);
  }

  // Ensure output directory exists
  const outputDir = path.dirname(outputFile);
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  // Write index
  fs.writeFileSync(outputFile, JSON.stringify(index, null, 2));

  console.log('');
  console.log(`Search index built with ${index.length} entries.`);
  console.log(`Output: ${outputFile}`);
}

main();
