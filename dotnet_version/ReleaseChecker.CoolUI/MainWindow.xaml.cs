using System.Collections.ObjectModel;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Windows;
using Forms = System.Windows.Forms;
using WpfMessageBox = System.Windows.MessageBox;

namespace ReleaseChecker.CoolUI;

public partial class MainWindow : Window
{
    private readonly ObservableCollection<ScanResult> _results = new();
    private readonly string _configPath;
    private Dictionary<string, string> _folderEncodingRules = new(StringComparer.OrdinalIgnoreCase);

    public MainWindow()
    {
        InitializeComponent();
        Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);
        ResultsGrid.ItemsSource = _results;
        _configPath = LocateConfigPath();
        _ = LoadConfigAsync(showMessage: false);
    }

    private void OnShowCheckClicked(object sender, RoutedEventArgs e) => SetMode(isConvertMode: false);

    private void OnShowConvertClicked(object sender, RoutedEventArgs e) => SetMode(isConvertMode: true);

    private void SetMode(bool isConvertMode)
    {
        if (CheckView is null || EncodeConvertView is null)
            return;

        CheckView.Visibility = isConvertMode ? Visibility.Collapsed : Visibility.Visible;
        EncodeConvertView.Visibility = isConvertMode ? Visibility.Visible : Visibility.Collapsed;
        CheckActionButtons.Visibility = isConvertMode ? Visibility.Collapsed : Visibility.Visible;
        ConvertModeBadge.Visibility = isConvertMode ? Visibility.Visible : Visibility.Collapsed;
        ModeSummaryText.Text = isConvertMode
            ? "概要: 指定フォルダの文字コードを一括変換"
            : "概要: 文字コード検出・キーワード確認・CSV出力";

        CheckModeButton.Background = isConvertMode ? System.Windows.Media.Brushes.Transparent : (System.Windows.Media.Brush)FindResource("Accent");
        CheckModeButton.Foreground = isConvertMode ? (System.Windows.Media.Brush)FindResource("MutedInk") : new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(7, 16, 29));
        ConvertModeButton.Background = isConvertMode ? (System.Windows.Media.Brush)FindResource("Accent") : System.Windows.Media.Brushes.Transparent;
        ConvertModeButton.Foreground = isConvertMode ? new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(7, 16, 29)) : (System.Windows.Media.Brush)FindResource("MutedInk");
    }

    private async void OnLoadConfigClicked(object sender, RoutedEventArgs e) => await LoadConfigAsync(showMessage: true);

    private async void OnSaveConfigClicked(object sender, RoutedEventArgs e)
    {
        try
        {
            var json = JsonSerializer.Serialize(ReadConfigFromUi(), JsonOptions());
            await File.WriteAllTextAsync(_configPath, json, new UTF8Encoding(encoderShouldEmitUTF8Identifier: false));
            AddLog($"設定を保存しました: {_configPath}");
            WpfMessageBox.Show(this, "設定を保存しました。", "設定保存", MessageBoxButton.OK, MessageBoxImage.Information);
        }
        catch (Exception ex)
        {
            WpfMessageBox.Show(this, ex.Message, "設定保存エラー", MessageBoxButton.OK, MessageBoxImage.Error);
        }
    }

    private async void OnScanClicked(object sender, RoutedEventArgs e)
    {
        var config = ReadConfigFromUi();
        if (string.IsNullOrWhiteSpace(config.RootDir) || !Directory.Exists(config.RootDir))
        {
            WpfMessageBox.Show(this, "対象フォルダが存在しません。", "パス確認", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        _results.Clear();
        LogBox.Clear();
        ScanProgress.Value = 0;
        ProgressText.Text = "0%";
        CsvOutputText.Text = "CSV未出力";
        StatusText.Text = "実行中";
        AddLog($"スキャン開始: {config.RootDir}");

        try
        {
            var files = EnumerateFiles(config).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
            FilesCountText.Text = files.Count.ToString();
            var matches = 0;
            if (files.Count == 0)
            {
                ScanProgress.Value = 100;
                ProgressText.Text = "100%";
            }

            for (var i = 0; i < files.Count; i++)
            {
                var file = files[i];
                var result = await Task.Run(() => ScanFile(file, config));
                _results.Add(result);

                if (result.IsMatched)
                    matches++;

                MatchCountText.Text = matches.ToString();
                ScanProgress.Value = files.Count == 0 ? 100 : (i + 1) * 100.0 / files.Count;
                ProgressText.Text = $"{ScanProgress.Value:0}%";
                AddLog($"{i + 1}/{files.Count} {Path.GetFileName(file)} [{result.Encoding}]");
            }

            if (!string.IsNullOrWhiteSpace(config.OutputDir))
            {
                var outputPath = await ExportCsvAsync(config.OutputDir, _results, config.CsvEncoding);
                CsvOutputText.Text = $"CSV出力済み: {outputPath}";
                AddLog($"CSVを出力しました: {outputPath} ({ToDisplayEncoding(config.CsvEncoding)})");
                OpenOutputFolder(outputPath);
            }

            StatusText.Text = "完了";
            AddLog("スキャンが完了しました。");
        }
        catch (Exception ex)
        {
            StatusText.Text = "エラー";
            AddLog($"ERROR: {ex.Message}");
            WpfMessageBox.Show(this, ex.Message, "スキャンエラー", MessageBoxButton.OK, MessageBoxImage.Error);
        }
    }

    private void OnBrowseRootClicked(object sender, RoutedEventArgs e) => PickFolder(RootDirBox);
    private void OnBrowseOutputClicked(object sender, RoutedEventArgs e) => PickFolder(OutputDirBox);
    private void OnBrowseConvertRootClicked(object sender, RoutedEventArgs e) => PickFolder(ConvertRootDirBox);

    private async void OnConvertEncodingClicked(object sender, RoutedEventArgs e)
    {
        var rootDir = ConvertRootDirBox.Text.Trim();
        if (string.IsNullOrWhiteSpace(rootDir) || !Directory.Exists(rootDir))
        {
            WpfMessageBox.Show(this, "対象フォルダが存在しません。", "パス確認", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var targetEncoding = GetSelectedConvertEncoding();
        var patterns = SplitCsv(ConvertGlobsBox.Text).DefaultIfEmpty("*.sql").ToList();
        var recursive = ConvertRecursiveBox.IsChecked == true;
        var outputDir = Path.Combine(rootDir, $"エンコード変換結果_{DateTime.Now:yyyyMMdd_HHmmss}");

        ConvertLogBox.Clear();
        ConvertProgress.Value = 0;
        ConvertProgressText.Text = "0%";
        ConvertOutputText.Text = "変換結果未出力";
        ConvertStatusText.Text = "実行中";
        ConvertedCountText.Text = "0";
        AddConvertLog($"変換開始: {rootDir}");
        AddConvertLog($"変換後エンコード: {ToDisplayEncoding(targetEncoding)}");

        try
        {
            var option = recursive ? SearchOption.AllDirectories : SearchOption.TopDirectoryOnly;
            var files = patterns
                .Where(static pattern => !string.IsNullOrWhiteSpace(pattern))
                .SelectMany(pattern => Directory.EnumerateFiles(rootDir, pattern.Trim(), option))
                .Distinct(StringComparer.OrdinalIgnoreCase)
                .ToList();

            ConvertFilesCountText.Text = files.Count.ToString();
            if (files.Count == 0)
            {
                ConvertProgress.Value = 100;
                ConvertProgressText.Text = "100%";
            }

            var converted = 0;
            Directory.CreateDirectory(outputDir);

            for (var i = 0; i < files.Count; i++)
            {
                var sourcePath = files[i];
                await Task.Run(() => ConvertFileEncoding(rootDir, sourcePath, outputDir, targetEncoding));
                converted++;

                ConvertedCountText.Text = converted.ToString();
                ConvertProgress.Value = files.Count == 0 ? 100 : (i + 1) * 100.0 / files.Count;
                ConvertProgressText.Text = $"{ConvertProgress.Value:0}%";
                AddConvertLog($"{i + 1}/{files.Count} {Path.GetFileName(sourcePath)}");
            }

            ConvertStatusText.Text = "完了";
            ConvertOutputText.Text = $"変換結果: {outputDir}";
            AddConvertLog($"変換が完了しました: {outputDir}");
            OpenFolder(outputDir);
        }
        catch (Exception ex)
        {
            ConvertStatusText.Text = "エラー";
            AddConvertLog($"ERROR: {ex.Message}");
            WpfMessageBox.Show(this, ex.Message, "エンコード変換エラー", MessageBoxButton.OK, MessageBoxImage.Error);
        }
    }

    private void PickFolder(System.Windows.Controls.TextBox target)
    {
        using var dialog = new Forms.FolderBrowserDialog();
        dialog.InitialDirectory = Directory.Exists(target.Text) ? target.Text : Environment.GetFolderPath(Environment.SpecialFolder.Desktop);
        if (dialog.ShowDialog() == Forms.DialogResult.OK)
            target.Text = dialog.SelectedPath;
    }

    private async Task LoadConfigAsync(bool showMessage)
    {
        try
        {
            if (!File.Exists(_configPath))
            {
                AddLog($"設定ファイルが見つかりません: {_configPath}");
                return;
            }

            var json = await File.ReadAllTextAsync(_configPath, Encoding.UTF8);
            var config = JsonSerializer.Deserialize<AppConfig>(json, JsonOptions()) ?? new AppConfig();
            ApplyConfigToUi(config);
            AddLog($"設定を読み込みました: {_configPath}");

            if (showMessage)
                WpfMessageBox.Show(this, "設定を読み込みました。", "設定読込", MessageBoxButton.OK, MessageBoxImage.Information);
        }
        catch (Exception ex)
        {
            AddLog($"設定読込エラー: {ex.Message}");
            if (showMessage)
                WpfMessageBox.Show(this, ex.Message, "設定読込エラー", MessageBoxButton.OK, MessageBoxImage.Error);
        }
    }

    private static string LocateConfigPath()
    {
        var dir = AppContext.BaseDirectory;
        while (!string.IsNullOrWhiteSpace(dir))
        {
            var candidate = Path.Combine(dir, "config.json");
            if (File.Exists(candidate))
                return candidate;

            var parent = Directory.GetParent(dir);
            if (parent is null)
                break;
            dir = parent.FullName;
        }

        return Path.Combine(AppContext.BaseDirectory, "config.json");
    }

    private AppConfig ReadConfigFromUi() => new()
    {
        RootDir = RootDirBox.Text.Trim(),
        FileGlobs = SplitCsv(GlobsBox.Text).DefaultIfEmpty("*.sql").ToList(),
        Recursive = RecursiveBox.IsChecked == true,
        OutputDir = OutputDirBox.Text.Trim(),
        CsvEncoding = ToConfigEncoding(CsvEncodingBox.Text),
        EnableKeywordCheck = KeywordBox.IsChecked == true,
        EnableEncodingCheck = EncodingBox.IsChecked == true,
        Keywords = SplitLines(KeywordsBox.Text).ToList(),
        FolderEncodingRules = new Dictionary<string, string>(_folderEncodingRules, StringComparer.OrdinalIgnoreCase)
    };

    private void ApplyConfigToUi(AppConfig config)
    {
        _folderEncodingRules = new Dictionary<string, string>(config.FolderEncodingRules, StringComparer.OrdinalIgnoreCase);
        RootDirBox.Text = config.RootDir;
        GlobsBox.Text = string.Join(", ", config.FileGlobs);
        OutputDirBox.Text = config.OutputDir;
        CsvEncodingBox.Text = ToDisplayEncoding(config.CsvEncoding);
        RecursiveBox.IsChecked = config.Recursive;
        KeywordBox.IsChecked = config.EnableKeywordCheck;
        EncodingBox.IsChecked = config.EnableEncodingCheck;
        KeywordsBox.Text = string.Join(Environment.NewLine, config.Keywords);
    }

    private static IEnumerable<string> EnumerateFiles(AppConfig config)
    {
        var option = config.Recursive ? SearchOption.AllDirectories : SearchOption.TopDirectoryOnly;
        foreach (var glob in config.FileGlobs.Where(static item => !string.IsNullOrWhiteSpace(item)))
        {
            foreach (var file in Directory.EnumerateFiles(config.RootDir, glob.Trim(), option))
                yield return file;
        }
    }

    private static ScanResult ScanFile(string path, AppConfig config)
    {
        var bytes = File.ReadAllBytes(path);
        var detection = config.EnableEncodingCheck ? DetectEncoding(bytes) : EncodingDetection.Skipped();
        var text = ReadText(bytes, detection.ConfigName);
        var foundKeywords = config.EnableKeywordCheck && text is not null
            ? config.Keywords
                .Where(keyword => !string.IsNullOrWhiteSpace(keyword) && text.Contains(keyword, StringComparison.OrdinalIgnoreCase))
                .Distinct(StringComparer.OrdinalIgnoreCase)
                .ToList()
            : new List<string>();
        var relativePath = Path.GetRelativePath(config.RootDir, path);
        var relativeFolder = Path.GetDirectoryName(relativePath) ?? string.Empty;
        var expectedEncoding = ResolveExpectedEncoding(relativePath, config);
        var encodingCheck = !config.EnableEncodingCheck || string.Equals(NormalizeEncoding(detection.ConfigName), NormalizeEncoding(expectedEncoding), StringComparison.OrdinalIgnoreCase)
            ? "OK"
            : "NG";
        var keywordCheck = !config.EnableKeywordCheck || foundKeywords.Count == 0 ? "OK" : "NG";

        return new ScanResult
        {
            Path = path,
            RelativeFolderPath = relativeFolder,
            FileName = Path.GetFileName(path),
            Size = bytes.LongLength,
            Encoding = ToDisplayEncoding(detection.ConfigName),
            ConfigEncoding = detection.ConfigName,
            Confidence = detection.Confidence,
            Evidence = detection.Evidence,
            ExpectedEncoding = expectedEncoding,
            FoundKeywords = foundKeywords,
            EncodingCheck = encodingCheck,
            KeywordCheck = keywordCheck,
            FinalResult = encodingCheck == "OK" && keywordCheck == "OK" ? "OK" : "NG",
            MatchCount = foundKeywords.Count
        };
    }

    private static EncodingDetection DetectEncoding(byte[] bytes)
    {
        if (bytes.Length >= 3 && bytes[0] == 0xEF && bytes[1] == 0xBB && bytes[2] == 0xBF)
            return new EncodingDetection("utf-8-sig", 100, """{"bom":"utf-8"}""");
        if (bytes.Length >= 2 && bytes[0] == 0xFF && bytes[1] == 0xFE)
            return new EncodingDetection("utf-16-le", 100, """{"bom":"utf-16-le"}""");
        if (bytes.Length >= 2 && bytes[0] == 0xFE && bytes[1] == 0xFF)
            return new EncodingDetection("utf-16-be", 100, """{"bom":"utf-16-be"}""");
        if (bytes.All(static value => value < 0x80 || value is 0x09 or 0x0A or 0x0D))
            return new EncodingDetection("ascii", 100, """{"ascii":true}""");
        if (IsValidUtf8(bytes))
            return new EncodingDetection("utf-8", 85, """{"utf8_valid":true}""");

        var cp932Hint = CountCp932LeadBytes(bytes);
        var confidence = Math.Min(100, 70 + cp932Hint);
        var evidence = JsonSerializer.Serialize(new Dictionary<string, object>
        {
            ["cp932_hint"] = cp932Hint,
            ["utf8_valid"] = false
        });
        return new EncodingDetection("cp932", confidence, evidence);
    }

    private static string? ReadText(byte[] bytes, string encodingName)
    {
        try
        {
            var encoding = encodingName switch
            {
                "utf-8-bom" or "utf-8" or "ascii" => new UTF8Encoding(false, true),
                "utf-16-le" => Encoding.Unicode,
                "utf-16-be" => Encoding.BigEndianUnicode,
                "cp932" => Encoding.GetEncoding(932),
                _ => Encoding.UTF8
            };
            return encoding.GetString(bytes);
        }
        catch
        {
            return null;
        }
    }

    private static void ConvertFileEncoding(string rootDir, string sourcePath, string outputDir, string targetEncoding)
    {
        var bytes = File.ReadAllBytes(sourcePath);
        var detection = DetectEncoding(bytes);
        var text = ReadText(bytes, detection.ConfigName);
        if (text is null)
            throw new InvalidOperationException($"ファイルを読み込めません: {sourcePath}");

        var relativePath = Path.GetRelativePath(rootDir, sourcePath);
        var outputPath = Path.Combine(outputDir, relativePath);
        var parent = Path.GetDirectoryName(outputPath);
        if (!string.IsNullOrWhiteSpace(parent))
            Directory.CreateDirectory(parent);

        File.WriteAllText(outputPath, text, ResolveCsvEncoding(targetEncoding));
    }

    private static bool IsValidUtf8(byte[] bytes)
    {
        try
        {
            _ = new UTF8Encoding(false, true).GetString(bytes);
            return true;
        }
        catch (DecoderFallbackException)
        {
            return false;
        }
    }

    private static async Task<string> ExportCsvAsync(string outputDir, IEnumerable<ScanResult> results, string csvEncoding)
    {
        Directory.CreateDirectory(outputDir);
        var outputPath = Path.Combine(outputDir, $"スキャン結果_{DateTime.Now:yyyyMMdd_HHmmss}.csv");
        var csv = new StringBuilder();
        csv.AppendLine("相対フォルダパス,ファイル名,サイズ(bytes),検出エンコード,信頼度(%),検出根拠,期待エンコード,発見キーワード,エンコードチェック,キーワードチェック,最終判定");
        foreach (var result in results)
        {
            csv.AppendLine(string.Join(",", new[]
            {
                Csv(result.RelativeFolderPath),
                Csv(result.FileName),
                result.Size.ToString(),
                Csv(result.Encoding),
                result.Confidence.ToString("0.#"),
                Csv(result.Evidence),
                Csv(ToCsvEncodingLabel(result.ExpectedEncoding)),
                Csv(SerializeFoundKeywords(result.FoundKeywords)),
                Csv(result.EncodingCheck),
                Csv(result.KeywordCheck),
                Csv(result.FinalResult)
            }));
        }

        await File.WriteAllTextAsync(outputPath, csv.ToString(), ResolveCsvEncoding(csvEncoding));
        return outputPath;
    }

    private static void OpenOutputFolder(string outputPath)
    {
        if (!File.Exists(outputPath))
            return;

        Process.Start(new ProcessStartInfo
        {
            FileName = "explorer.exe",
            Arguments = $"/select,\"{outputPath}\"",
            UseShellExecute = true
        });
    }

    private static void OpenFolder(string folderPath)
    {
        if (!Directory.Exists(folderPath))
            return;

        Process.Start(new ProcessStartInfo
        {
            FileName = "explorer.exe",
            Arguments = $"\"{folderPath}\"",
            UseShellExecute = true
        });
    }

    private static Encoding ResolveCsvEncoding(string csvEncoding)
    {
        return ToConfigEncoding(csvEncoding) switch
        {
            "utf-8" => new UTF8Encoding(encoderShouldEmitUTF8Identifier: false),
            "shift_jis" or "cp932" => Encoding.GetEncoding(932),
            _ => new UTF8Encoding(encoderShouldEmitUTF8Identifier: true)
        };
    }

    private static string ResolveExpectedEncoding(string relativePath, AppConfig config)
    {
        var normalizedRelative = NormalizePath(relativePath);
        var bestMatch = config.FolderEncodingRules
            .Where(rule => normalizedRelative.StartsWith(NormalizePath(rule.Key), StringComparison.OrdinalIgnoreCase))
            .OrderByDescending(rule => NormalizePath(rule.Key).Length)
            .FirstOrDefault();

        if (!string.IsNullOrWhiteSpace(bestMatch.Key))
            return ToConfigEncoding(bestMatch.Value);

        return ToConfigEncoding(config.CsvEncoding);
    }

    private static string NormalizePath(string path) => path.Replace('/', '\\').Trim('\\');

    private static string NormalizeEncoding(string encoding) => ToConfigEncoding(encoding) switch
    {
        "utf-8-bom" => "utf-8-sig",
        "shift_jis" => "cp932",
        var other => other
    };

    private static int CountCp932LeadBytes(byte[] bytes)
    {
        var count = 0;
        foreach (var value in bytes)
        {
            if ((value >= 0x81 && value <= 0x9F) || (value >= 0xE0 && value <= 0xFC))
                count++;
        }

        return count;
    }

    private static string SerializeFoundKeywords(IReadOnlyCollection<string> foundKeywords)
    {
        if (foundKeywords.Count == 0)
            return "{}";

        var values = foundKeywords.ToDictionary(keyword => keyword, _ => true);
        return JsonSerializer.Serialize(values, JsonOptions());
    }

    private static string ToConfigEncoding(string? value)
    {
        var normalized = (value ?? string.Empty).Trim().Replace("_", "-").ToLowerInvariant();
        return normalized switch
        {
            "" => "utf-8-sig",
            "utf8 bom" or "utf-8 bom" or "utf8-bom" or "utf-8-bom" or "utf-8-sig" => "utf-8-sig",
            "utf8" or "utf-8" => "utf-8",
            "shift-jis" or "shift jis" or "sjis" or "cp932" => "cp932",
            _ => normalized
        };
    }

    private static string ToDisplayEncoding(string? value)
    {
        return ToConfigEncoding(value) switch
        {
            "utf-8-sig" => "UTF-8 BOM",
            "utf-8" => "UTF-8",
            "cp932" => "CP932 / Shift_JIS",
            "shift_jis" => "Shift_JIS",
            var other => other
        };
    }

    private string GetSelectedConvertEncoding()
    {
        if (ConvertUtf8Radio.IsChecked == true)
            return "utf-8";
        if (ConvertCp932Radio.IsChecked == true)
            return "cp932";
        return "utf-8-sig";
    }

    private static string ToCsvEncodingLabel(string? value)
    {
        return ToConfigEncoding(value) switch
        {
            "utf-8-sig" => "utf-8-bom",
            "utf-8" => "utf-8",
            "cp932" => "Shift_JIS",
            "shift_jis" => "Shift_JIS",
            var other => other
        };
    }

    private static string Csv(string value) => $"\"{value.Replace("\"", "\"\"")}\"";

    private static IEnumerable<string> SplitCsv(string? value) =>
        (value ?? string.Empty).Split(',', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);

    private static IEnumerable<string> SplitLines(string? value) =>
        (value ?? string.Empty).Split(new[] { "\r\n", "\n", "," }, StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);

    private static JsonSerializerOptions JsonOptions() => new()
    {
        WriteIndented = true,
        PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower,
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull
    };

    private void AddLog(string message)
    {
        LogBox.AppendText($"[{DateTime.Now:HH:mm:ss}] {message}{Environment.NewLine}");
        LogBox.ScrollToEnd();
    }

    private void AddConvertLog(string message)
    {
        ConvertLogBox.AppendText($"[{DateTime.Now:HH:mm:ss}] {message}{Environment.NewLine}");
        ConvertLogBox.ScrollToEnd();
    }
}

public sealed class AppConfig
{
    public string RootDir { get; set; } = string.Empty;
    public List<string> FileGlobs { get; set; } = new() { "*.sql" };
    public bool Recursive { get; set; } = true;
    public string OutputDir { get; set; } = string.Empty;
    public string CsvEncoding { get; set; } = "utf-8-sig";
    public bool EnableKeywordCheck { get; set; } = true;
    public bool EnableEncodingCheck { get; set; } = true;
    public List<string> Keywords { get; set; } = new();
    public Dictionary<string, string> FolderEncodingRules { get; set; } = new();
}

public sealed class ScanResult
{
    public string Path { get; set; } = string.Empty;
    public string RelativeFolderPath { get; set; } = string.Empty;
    public string FileName { get; set; } = string.Empty;
    public long Size { get; set; }
    public string Encoding { get; set; } = "unknown";
    public string ConfigEncoding { get; set; } = "unknown";
    public double Confidence { get; set; }
    public string Evidence { get; set; } = "{}";
    public string ExpectedEncoding { get; set; } = "utf-8-sig";
    public List<string> FoundKeywords { get; set; } = new();
    public string EncodingCheck { get; set; } = "OK";
    public string KeywordCheck { get; set; } = "OK";
    public string FinalResult { get; set; } = "OK";
    public int MatchCount { get; set; }
    public bool IsMatched => MatchCount > 0;
    public string SizeText => Size < 1024 ? $"{Size} B" : $"{Size / 1024.0:F1} KB";
    public string MatchText => IsMatched ? $"{MatchCount} 件" : "-";
}

public sealed record EncodingDetection(string ConfigName, double Confidence, string Evidence)
{
    public static EncodingDetection Skipped() => new("skipped", 0, "{}");
}
