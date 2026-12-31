# Security policy

## Report a vulnerability privately

Use **Security → Report a vulnerability** on this repository if available. If the option is missing, contact [839 Studio](https://839studio.shtunda13.com) and request a private channel for a toolkit security report. Keep the initial message brief and omit sensitive details. Please avoid public issues, pull requests and discussions until the risk has been assessed.

Once a private channel is available, include the affected commit or version, operating system, relevant tool versions, impact and minimal steps using synthetic inputs. Mention whether the problem also occurs on the latest `main`. Never send credentials, customer files or private transcripts. If a key has already been exposed, revoke or rotate it through its provider.

The maintainer reviews reports against `main`. Please coordinate disclosure timing with the maintainer so users can receive a fix or mitigation.

## Protect production material

- Use trusted media, tools and model files. Treat the CLI as a local editing tool. It does not isolate decoders from the rest of your machine.
- Run as a regular user in a private working directory. Keep original footage separate from generated files.
- Inspect exports before sharing. FCPXML links to the source with an absolute file URI, which can reveal account names and folder structure. Plans, subtitles and review pages may contain dialogue. Video and screenshots may identify people or locations.
- Reproduce bugs with the demo. Avoid uploading project folders, environment files or full command output to public services.
