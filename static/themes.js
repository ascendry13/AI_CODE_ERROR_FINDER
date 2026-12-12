window.LANGUAGE_THEMES = {
  auto: {
    label: "Auto-detect",
    monacoLang: "python",
    ext: "snippet.txt",
    icon: "AI",
    title: "AI Code Error Finder",
    tagline: "Automatic language detection with inline diagnostics and one-click repair.",
    accent: "#38bdf8",
    accent2: "#818cf8",
    bgTint: "#0b1120",
    scene: { shape: "icosahedron", color1: 0x38bdf8, color2: 0x818cf8, speed: 0.45 },
    loadingMessages: [
      "Detecting language & scanning AST...",
      "Tracing runtime and logic paths...",
      "Synthesizing minimal patch..."
    ],
    starterCode: `def average(nums)\n    total = 0\n    for n in nums:\n        total += n\n    retrun total / len(nums)\n\nprint(average([10, 20, 30]))`
  },
  python: {
    label: "Python",
    monacoLang: "python",
    ext: "main.py",
    icon: "PY",
    title: "Python Studio",
    tagline: "AST-verified syntax, indentation, and runtime bug repair.",
    accent: "#3b82f6",
    accent2: "#facc15",
    bgTint: "#0a1224",
    scene: { shape: "hexagon", color1: 0x3b82f6, color2: 0xfacc15, speed: 0.5 },
    loadingMessages: [
      "Inspecting Python indentation & colons...",
      "Checking scope and built-in calls...",
      "Validating fix with ast.parse..."
    ],
    starterCode: `def greet_users(names):\n    for name in names\n        pritn(f"Hello, {name}")\n\ngreet_users(["Ada", "Grace"])`
  },
  javascript: {
    label: "JavaScript",
    monacoLang: "javascript",
    ext: "app.js",
    icon: "JS",
    title: "JavaScript Lab",
    tagline: "Catch async pitfalls, missing brackets, and runtime reference errors.",
    accent: "#facc15",
    accent2: "#f97316",
    bgTint: "#161208",
    scene: { shape: "cube", color1: 0xfacc15, color2: 0xf97316, speed: 0.6 },
    loadingMessages: [
      "Scanning closures & async blocks...",
      "Checking Node syntax compatibility...",
      "Preparing clean ES patch..."
    ],
    starterCode: `function sumPrices(items) {\n  let total = 0;\n  for (let i = 0; i <= items.length; i++) {\n    total += items[i].price;\n  }\n  return total\n}\nconsole.log(sumPrices([{ price: 10 }, { price: 20 }]));`
  },
  typescript: {
    label: "TypeScript",
    monacoLang: "typescript",
    ext: "index.ts",
    icon: "TS",
    title: "TypeScript Forge",
    tagline: "Type-aware static analysis and interface repair.",
    accent: "#38bdf8",
    accent2: "#0284c7",
    bgTint: "#091526",
    scene: { shape: "cube", color1: 0x38bdf8, color2: 0x0284c7, speed: 0.5 },
    loadingMessages: [
      "Checking TypeScript interfaces & generics...",
      "Verifying return types and null safety...",
      "Generating typed patch..."
    ],
    starterCode: `interface User {\n  id: number;\n  name: string;\n}\n\nfunction formatUser(user: User): string {\n  return user.id + ": " + user.nmae;\n}`
  },
  java: {
    label: "Java",
    monacoLang: "java",
    ext: "Main.java",
    icon: "JV",
    title: "Java Workspace",
    tagline: "Resolve class, type, semicolon, and null-safety bugs.",
    accent: "#f97316",
    accent2: "#ef4444",
    bgTint: "#1a0f0a",
    scene: { shape: "ring", color1: 0xf97316, color2: 0xef4444, speed: 0.55 },
    loadingMessages: [
      "Inspecting class & method signatures...",
      "Checking semicolons and types...",
      "Compiling minimal fix..."
    ],
    starterCode: `public class Main {\n    public static void main(String[] args) {\n        int count = "5";\n        System.out.println(count + 1)\n    }\n}`
  },
  c: {
    label: "C",
    monacoLang: "c",
    ext: "main.c",
    icon: "C",
    title: "C Systems Bench",
    tagline: "Pointer, header, memory, and gcc -fsyntax-only checks.",
    accent: "#60a5fa",
    accent2: "#94a3b8",
    bgTint: "#0c1320",
    scene: { shape: "octahedron", color1: 0x60a5fa, color2: 0x94a3b8, speed: 0.4 },
    loadingMessages: [
      "Checking pointers & headers...",
      "Scanning loop bounds and semicolons...",
      "Verifying C syntax..."
    ],
    starterCode: `#include <stdio.h>\n\nint main() {\n    int x = 10\n    if (x = 5) {\n        printf("x is %d\\n", x);\n    }\n    return 0;\n}`
  },
  cpp: {
    label: "C++",
    monacoLang: "cpp",
    ext: "main.cpp",
    icon: "C++",
    title: "C++ Engine",
    tagline: "STL, template, reference, and g++ syntax verification.",
    accent: "#818cf8",
    accent2: "#38bdf8",
    bgTint: "#0e1024",
    scene: { shape: "octahedron", color1: 0x818cf8, color2: 0x38bdf8, speed: 0.5 },
    loadingMessages: [
      "Analyzing templates & STL usage...",
      "Checking references and braces...",
      "Validating with g++ rules..."
    ],
    starterCode: `#include <iostream>\n#include <vector>\n\nint main() {\n    std::vector<int> nums = {1, 2, 3};\n    for (int i = 0; i <= nums.size(); i++) {\n        std::cout << nums[i] << std::endl\n    }\n    return 0;\n}`
  },
  csharp: {
    label: "C#",
    monacoLang: "csharp",
    ext: "Program.cs",
    icon: "C#",
    title: "C# .NET Studio",
    tagline: "Clean LINQ, async/await, and type error diagnostics.",
    accent: "#a855f7",
    accent2: "#6366f1",
    bgTint: "#140d24",
    scene: { shape: "cube", color1: 0xa855f7, color2: 0x6366f1, speed: 0.5 },
    loadingMessages: [
      "Inspecting namespaces & types...",
      "Checking async/await & semicolons...",
      "Building clean C# fix..."
    ],
    starterCode: `using System;\n\nclass Program {\n    static void Main() {\n        string name = null;\n        Console.WriteLine(name.Length)\n    }\n}`
  },
  go: {
    label: "Go",
    monacoLang: "go",
    ext: "main.go",
    icon: "GO",
    title: "Go Concurrency",
    tagline: "Unused imports, short-var declarations, and gofmt checks.",
    accent: "#22d3ee",
    accent2: "#06b6d4",
    bgTint: "#071820",
    scene: { shape: "node", color1: 0x22d3ee, color2: 0x06b6d4, speed: 0.55 },
    loadingMessages: [
      "Checking Go packages & exports...",
      "Scanning error returns & braces...",
      "Formatting with gofmt rules..."
    ],
    starterCode: `package main\n\nimport "fmt"\n\nfunc main() {\n    msg := "hello"\n    fmt.Println(msgg)\n}`
  },
  rust: {
    label: "Rust",
    monacoLang: "rust",
    ext: "main.rs",
    icon: "RS",
    title: "Rust Safety Lab",
    tagline: "Borrow-checker hints, mutability, and lifetime fixes.",
    accent: "#fb923c",
    accent2: "#ea580c",
    bgTint: "#1b1008",
    scene: { shape: "tetrahedron", color1: 0xfb923c, color2: 0xea580c, speed: 0.5 },
    loadingMessages: [
      "Checking ownership & mutability...",
      "Inspecting match arms & semicolons...",
      "Synthesizing safe Rust fix..."
    ],
    starterCode: `fn main() {\n    let x = 5;\n    x = 10;\n    println!("x = {}", x)\n}`
  },
  php: {
    label: "PHP",
    monacoLang: "php",
    ext: "index.php",
    icon: "PHP",
    title: "PHP Server",
    tagline: "Catch missing $, semicolons, and php -l syntax errors.",
    accent: "#8b5cf6",
    accent2: "#c084fc",
    bgTint: "#130e22",
    scene: { shape: "hexagon", color1: 0x8b5cf6, color2: 0xc084fc, speed: 0.45 },
    loadingMessages: [
      "Scanning PHP tags & variables...",
      "Checking array syntax & semicolons...",
      "Running php -l validation..."
    ],
    starterCode: `<?php\nfunction add($a, $b) {\n    return $a + b;\n}\necho add(2, 3)\n?>`
  },
  ruby: {
    label: "Ruby",
    monacoLang: "ruby",
    ext: "app.rb",
    icon: "RB",
    title: "Ruby Craft",
    tagline: "Fix missing end blocks, symbols, and method typos.",
    accent: "#f43f5e",
    accent2: "#fb7185",
    bgTint: "#1c0a12",
    scene: { shape: "octahedron", color1: 0xf43f5e, color2: 0xfb7185, speed: 0.5 },
    loadingMessages: [
      "Checking do/end blocks...",
      "Inspecting method calls & hashes...",
      "Polishing Ruby snippet..."
    ],
    starterCode: `def greet(name)\n  puts "Hello, #{nmae}"\n\ngreet("Ruby")`
  },
  kotlin: {
    label: "Kotlin",
    monacoLang: "kotlin",
    ext: "Main.kt",
    icon: "KT",
    title: "Kotlin Studio",
    tagline: "Null-safety, val/var, and collection bug repair.",
    accent: "#c084fc",
    accent2: "#fb923c",
    bgTint: "#160e22",
    scene: { shape: "tetrahedron", color1: 0xc084fc, color2: 0xfb923c, speed: 0.52 },
    loadingMessages: [
      "Checking null-safety & val/var...",
      "Inspecting lambdas & types...",
      "Preparing Kotlin fix..."
    ],
    starterCode: `fun main() {\n    val name: String = null\n    println(name.length)\n}`
  },
  swift: {
    label: "Swift",
    monacoLang: "swift",
    ext: "main.swift",
    icon: "SW",
    title: "Swift Playground",
    tagline: "Optionals, guard statements, and type safety fixes.",
    accent: "#f97316",
    accent2: "#fbbf24",
    bgTint: "#1a1009",
    scene: { shape: "ring", color1: 0xf97316, color2: 0xfbbf24, speed: 0.55 },
    loadingMessages: [
      "Unwrapping optionals safely...",
      "Checking let/var & closures...",
      "Generating Swift patch..."
    ],
    starterCode: `func doubleValue(_ n: Int) -> Int {\n    return n * 2\n}\nlet result = doubleValue("5")\nprint(result)`
  },
  sql: {
    label: "SQL",
    monacoLang: "sql",
    ext: "query.sql",
    icon: "SQL",
    title: "SQL Query Lab",
    tagline: "Fix JOIN clauses, GROUP BY, quotes, and keyword typos.",
    accent: "#10b981",
    accent2: "#34d399",
    bgTint: "#071a14",
    scene: { shape: "cylinder", color1: 0x10b981, color2: 0x34d399, speed: 0.42 },
    loadingMessages: [
      "Checking SELECT & JOIN clauses...",
      "Verifying GROUP BY & quotes...",
      "Refining SQL query..."
    ],
    starterCode: `SELECT id, name, COUNT(*)\nFORM users\nWHERE active = 1\nORDER BY created_at DESC;`
  },
  html: {
    label: "HTML",
    monacoLang: "html",
    ext: "index.html",
    icon: "HT",
    title: "HTML Markup",
    tagline: "Repair unclosed tags, broken attributes, and nesting.",
    accent: "#f97316",
    accent2: "#38bdf8",
    bgTint: "#18100c",
    scene: { shape: "cube", color1: 0xf97316, color2: 0x38bdf8, speed: 0.45 },
    loadingMessages: [
      "Checking tag balance & nesting...",
      "Validating attribute quotes...",
      "Cleaning HTML markup..."
    ],
    starterCode: `<div class="card>\n  <h2>Welcome</h2>\n  <p>Broken markup example\n</div>`
  },
  css: {
    label: "CSS",
    monacoLang: "css",
    ext: "styles.css",
    icon: "CS",
    title: "CSS Styler",
    tagline: "Fix missing semicolons, braces, and invalid property values.",
    accent: "#ec4899",
    accent2: "#8b5cf6",
    bgTint: "#1a0b18",
    scene: { shape: "ring", color1: 0xec4899, color2: 0x8b5cf6, speed: 0.5 },
    loadingMessages: [
      "Scanning selectors & braces...",
      "Checking property colons & units...",
      "Repairing stylesheet..."
    ],
    starterCode: `.card {\n  display: flex\n  background-color: #1e293b;\n  padding: 16px\n`
  }
};
