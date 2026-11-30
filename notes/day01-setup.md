# Day 1 - Toolchain setup

Date: 2026-11-30
Machine: Windows 11 Pro 10.0.26200 (standard user, no admin rights)

## Tool versions

| Tool | Required | Installed | Location / note |
|---|---|---|---|
| Java (JMeter runtime) | 17 (Temurin) | Temurin 17.0.21.1+2 | `C:\tools\jdk-17.0.21.1+2` (zip install, no admin) |
| Java (also present) | - | Oracle JDK 21.0.13 | `C:\Program Files\Java\jdk-21.0.13.0.3` (current default on PATH) |
| JMeter | 5.6.3 | 5.6.3 | `C:\tools\apache-jmeter-5.6.3` |
| JMeter Plugins Manager | latest | installed | `C:\tools\apache-jmeter-5.6.3\lib\ext\jmeter-plugins-manager.jar` |
| .NET SDK | 8 | **TODO** - only 10.0.102 present | |
| SSMS | - | 22.2.1 | |
| VS Code + C# | - | 1.148.0, C# + C# Dev Kit extensions | |
| Git | - | 2.53.0.windows.1 | |
| Python | 3 | 3.14 (pandas 3.1.1, matplotlib 3.11.2, openpyxl 3.1.5) | |
| Google Chrome | - | 158.0.8127.38 | |
| Node.js | 22 LTS (22.19+) | 24.15.0 | meets "22.19 or later" |
| Lighthouse | - | 13.6.0 | `npm install -g lighthouse` |

## Verification commands

```
java -version            -> java version "21.0.13" (default PATH); Temurin 17.0.21.1 at C:\tools\jdk-17.0.21.1+2
dotnet --list-sdks       -> 10.0.102  (8.x TODO)
git --version            -> git version 2.53.0.windows.1
python --version         -> Python 3.14.3
node -v                  -> v24.15.0
lighthouse --version     -> 13.6.0
jmeter.bat --version     -> 5.6.3 (run with JAVA_HOME = Temurin 17)
```

## Still to do

- [ ] Install .NET 8 SDK (needs admin, or a per-user install with `dotnet-install.ps1 -Channel 8.0`)
- [ ] `dotnet dev-certs https --trust`
- [ ] Open JMeter GUI, check Options > Plugins Manager - screenshot
- [ ] SSMS: connect with SQL Server Authentication (L&D credentials, Trust server certificate ticked), open `eShopCatalog_<name>` and `eShopIdentity_<name>` - screenshot

## Screenshots

- Plugins Manager: _add here_
- SSMS databases: _add here_

## Self-check: which tool does what?

- **Generates load:** JMeter (virtual users sending requests to the app).
- **Observes the app:** SSMS (database activity, queries, waits) together with the app's own
  logs/metrics; Chrome + Lighthouse observe the front end as a real user sees it.
- **Analyses results:** Python (pandas, matplotlib, openpyxl) on JMeter's .jtl output, plus
  JMeter's HTML dashboard and Lighthouse reports.

## Problems hit

- winget installs of Temurin 17 and .NET 8 failed with exit code 1602: the account is not an
  administrator, so the MSI installers could not elevate. Temurin 17 was installed from the zip
  into `C:\tools` instead.
