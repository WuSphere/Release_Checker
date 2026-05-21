# ReleaseChecker.CoolUI

Windows desktop UI implemented in C# / WPF.

## Build

```powershell
dotnet build dotnet_version\ReleaseChecker.CoolUI\ReleaseChecker.CoolUI.csproj
```

## Run

```powershell
dotnet run --project dotnet_version\ReleaseChecker.CoolUI\ReleaseChecker.CoolUI.csproj
```

The app loads `dotnet_version\config.json` when it can find it from the build output path. CSV export uses UTF-8 with BOM so Japanese and Chinese text is easier to open correctly in Excel.
