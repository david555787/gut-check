# Reflection

1. **What was your process?**

   First, I will determine the functional scope and interfaces of Gut Check. Then, I will develop it in stages: start by writing tests, followed by implementing the calculator and the guessing game, and finally running the tests, deploying it, and checking the results in the browser and the database.

2. **What AI tools and strategies did you use?**

   I used the Claude chat discussion function, split the steps, and asked it to explain the statistics and service layer code; I used Codex to write some tests, simulate calculations, APIs, database layers and the front end in the repository. Codex can modify files and run tests, and it belongs to the agentic use. The logs clearly recorded one instance of GPT-6 Sol High; the specific model of Claude was not recorded.

3. **Why did you choose this approach?**

   The poker card type determination and precise exhaustive search are the core of the project. I chose to write it myself to ensure that I can understand and interpret the results. The other parts will be assisted by AI, which can accelerate the development process. I will still read the code and verify the key results.

4. **Where did AI make a mistake?**

   The Postgres test cases written by Codex passed every time, but they would leave test records in the actual Neon database. It was only when I checked the database that I discovered the redundant data. Then I asked Codex to add a cleanup step for the tests. This made me realize that a successful test does not necessarily mean that the code has no side effects.

5. **How has your approach changed since before this course?**

   Now I am more accustomed to clearly stating the task scope and limitations first, and then checking the changes made by the AI. I will also verify its statements through tests, manual calculation examples and actual running results, rather than relying solely on its completion report.

6. **What would you do with more time?**

   I will include a chart to show how the error changes as the number of Monte Carlo simulations increases; I will also set up an independent environment for the database test to prevent the test from affecting the real data.
