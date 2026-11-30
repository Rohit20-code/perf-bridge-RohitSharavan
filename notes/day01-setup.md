# Day 1 - Toolchain setup

Date: 2026-11-30
Machine: Windows 11 Pro 10.0.26200 (standard user, no admin rights)

## Tool versions

| Tool | Required | Installed | Location / note |
|---|---|---|---|
| Java (JMeter runtime) | 17 (Temurin) | Temurin 17.0.21.1+2 | `C:\tools\jdk-17.0.21.1+2` (zip install, no admin) |
| Java (also present) | - | Oracle JDK 21.0.13 | `C:\Program Files\Java\jdk-21.0.13.0.3` (current default on PATH) |
| JMeter | 5.6.3 | 5.6.3 | `C:\tools\apache-jmeter-5.6.3` - runs on Temurin 17 via user variable `JM_LAUNCH` |
| JMeter Plugins Manager | latest | installed | `C:\tools\apache-jmeter-5.6.3\lib\ext\jmeter-plugins-manager.jar` |
| .NET SDK | 8 | 8.0.428 (runtime 8.0.34); 10.0.102 also present | `C:\Program Files\dotnet\sdk\8.0.428` |
| SSMS | - | 22.2.1 | |
| VS Code + C# | - | 1.148.0, C# + C# Dev Kit extensions | |
| Git | - | 2.53.0.windows.1 | |
| Python | 3 | 3.14.5 (pandas 3.1.1, matplotlib 3.11.2, openpyxl 3.1.5) | `C:\Users\rohit.sharavan\AppData\Local\Programs\Python\Python314` - run with `py` (see Problems hit) |
| Google Chrome | - | 158.0.8127.38 | |
| Node.js | 22 LTS (22.19+) | 24.15.0 | meets "22.19 or later" |
| Lighthouse | - | 13.6.0 | `npm install -g lighthouse` |

## Verification commands

```
java -version            -> java version "21.0.13" (default PATH); Temurin 17.0.21.1 at C:\tools\jdk-17.0.21.1+2
dotnet --list-sdks       -> 8.0.428, 10.0.102
git --version            -> git version 2.53.0.windows.1
py --version             -> Python 3.14.5
node -v                  -> v24.15.0
lighthouse --version     -> 13.6.0
jmeter.bat --version     -> 5.6.3 (uses Temurin 17 via JM_LAUNCH)
```

## Still to do

- [x] Install .NET 8 SDK (installed with admin credentials)
- [x] `dotnet dev-certs https --trust` (trusted localhost cert, valid to 2027-06-01)
- [x] Open JMeter GUI, check Options > Plugins Manager - screenshot
- [x] SSMS: connect to `(localdb)\MSSQLLocalDB` (Windows Authentication), open `eShopCatalog_RohitSharavan` and `eShopIdentity_RohitSharavan` - screenshot

## Screenshots

- Plugins Manager:

![JMeter Plugins Manager](screenshots/plugins-manager.png)

- SSMS databases:

![SSMS showing both eShop databases](screenshots/ssms-databases.png)

## Self-check: which tool does what?

- **Generates load:** JMeter (virtual users sending requests to the app).
- **Observes the app:** SSMS (database activity, queries, waits) together with the app's own
  logs/metrics; Chrome + Lighthouse observe the front end as a real user sees it.
- **Analyses results:** Python (pandas, matplotlib, openpyxl) on JMeter's .jtl output, plus
  JMeter's HTML dashboard and Lighthouse reports.

## Problems hit

- winget installs of Temurin 17 and .NET 8 failed with exit code 1602: the account is not an
  administrator, so the MSI installers could not elevate. Temurin 17 was installed from the zip
  into `C:\tools` instead; .NET 8 was installed from the official installer with admin credentials.
- `python` resolves to MSYS2's Python (`C:\msys64\mingw64\bin`, first on the system PATH), which
  has no pip or pandas. Workaround: use `py` (Python launcher), which runs the real Python 3.14.5.
- L&D asked me to use the local SQL Server (`(localdb)\MSSQLLocalDB`, Windows Authentication) instead of
  the Psiog SQL Server with SQL Server Authentication. Both eShop databases were created with
  `dotnet ef database update`.
