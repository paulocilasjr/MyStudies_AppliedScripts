Why it was built

AI assistants are increasingly used in research. They can write code, but results produced in a chat sandbox are limited in compute and leave no reproducible record.
Galaxy offers thousands of community-maintained tools, curated workflows, free compute and full provenance. Using it still means finding the right tool among thousands, filling in its form and checking each job by hand.
The Galaxy plugin brings the two together:
researchers describe an analysis in plain language;
the assistant finds the tools, fills in the parameters and runs them on Galaxy;
researchers review each step in their Galaxy history, where it can be inspected and reproduced.

Simpler than before: the open-source galaxy-mcp server already connected assistants to Galaxy, but it needed a local installation and an API key in a configuration file. The plugin needs only an install and a sign-in.


2. How it was built and availability

Hosted MCP server at mcp.galaxyproject.org. It is built on the Galaxy Project’s open-source galaxy-mcp libraries and calls Galaxy’s public API.
OAuth sign-in. Users enter their Galaxy API key on the service’s page, never in the chat. The key is stored encrypted, and the AI app gets only a revocable token.
Analysis skill. Instructions that tell the assistant to:
use live tool schemas;
check inputs before running;
submit once, then monitor;
verify results against the actual outputs.

Availability:
free and MIT-licensed: https://github.com/galaxyproject/galaxy-hosted-plugin
clients: Claude, Codex, ChatGPT, Grok and more;
Galaxy servers: usegalaxy.org, .eu, .org.au, .fr, .ca and the CFDE Workspace.



3. Features and functionality

About 40 tools cover the whole analysis cycle:
browse and upload data;
run tools and IWC workflows;
monitor jobs;
read results: tables, HTML, PDF reports and figures.

Interactive cards show histories and run status in the chat.
Examples (with videos):
RNA-seq: the assistant reproduces a published RNA-seq result with STAR, featureCounts and DESeq2 on usegalaxy.org and recovers the paper’s top gene. Video: https://github.com/galaxyproject/galaxy-hosted-plugin#reproduce-a-published-rna-seq-result
From a phone: the assistant follows a Galaxy Training Network tutorial to train a skin lesion classifier, detects data leakage, and reruns with a corrected split. Video: https://github.com/galaxyproject/galaxy-hosted-plugin#run-it-from-your-phone
