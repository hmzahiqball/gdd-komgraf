#nullable enable
using Godot;
using LorongSenja.Audio;
using LorongSenja.Environment;
using LorongSenja.Player;

namespace LorongSenja.UI;

/// <summary>
/// Pengendali Utama HUD, Bar Matahari Senja 7 Menit, Vignette, Transisi Cerita, Menu Jeda,
/// dan Sekuens Game Over Penunggu (TJ-7) — Muhammad Rafi Ardiyansyah (251511051).
/// </summary>
public partial class GameHud : CanvasLayer
{
    [ExportGroup("Pengaturan Timer Senja & Adegan Akhir")]
    [Export] public float SunsetDurationSeconds { get; set; } = 420.0f; // 7 menit = 420 detik
    [Export] public float CriticalTimeThreshold { get; set; } = 60.0f;  // Mulai vignette & detak jam
    [Export] public PackedScene? GhostModelScene { get; set; }
    [Export] public string MainMenuScenePath { get; set; } = "res://scenes/ui/main_menu.tscn";
    [Export] public bool EnableTestShortcutKeyT { get; set; } = true;

    private GameAudioManager? _audioManager;
    private PlayerController? _player;
    private LightingManager? _lightingManager;
    private Camera3D? _playerCamera;

    private Panel _vignettePanel = null!;
    private Control _hudRoot = null!;
    private Label _objectiveLabel = null!;
    private HBoxContainer _timerBox = null!;
    private ProgressBar _sunsetBar = null!;
    private Label _inventoryLabel = null!;
    private Label _promptLabel = null!;
    private Label _feedbackLabel = null!;

    private Panel _letterPanel = null!;
    private Label _letterTitle = null!;
    private Label _letterBody = null!;

    private ColorRect _transitionRect = null!;
    private Label _transitionLabel = null!;

    private Panel _pausePanel = null!;
    private Panel _endPanel = null!;
    private Label _endTitle = null!;
    private Label _endSubtitle = null!;
    private Button _btnRetry = null!;

    private float _remainingSeconds;
    private float _feedbackTimer;
    private float _sleepFadeTimer;
    private float _winFadeTimer;
    private float _jumpscareTimer;

    private bool _isTimerRunning;
    private bool _isCriticalActive;
    private bool _isGameEnded;

    public override void _Ready()
    {
        _audioManager = GetNodeOrNull<GameAudioManager>("GameAudioManager");
        GhostModelScene ??= GD.Load<PackedScene>("res://assets/models/rafi/siluet_penunggu.glb");

        _vignettePanel = GetNode<Panel>("VignettePanel");
        _hudRoot = GetNode<Control>("HudRoot");
        _objectiveLabel = GetNode<Label>("HudRoot/ObjectiveLabel");
        _timerBox = GetNode<HBoxContainer>("HudRoot/TimerBox");
        _sunsetBar = GetNode<ProgressBar>("HudRoot/TimerBox/SunsetBar");
        _inventoryLabel = GetNode<Label>("HudRoot/InventoryLabel");
        _promptLabel = GetNode<Label>("HudRoot/PromptLabel");
        _feedbackLabel = GetNode<Label>("HudRoot/FeedbackLabel");

        _letterPanel = GetNode<Panel>("LetterPanel");
        _letterTitle = GetNode<Label>("LetterPanel/VBox/LetterTitle");
        _letterBody = GetNode<Label>("LetterPanel/VBox/LetterBody");

        _transitionRect = GetNode<ColorRect>("TransitionRect");
        _transitionLabel = GetNode<Label>("TransitionRect/TransitionLabel");

        _pausePanel = GetNode<Panel>("PausePanel");
        _endPanel = GetNode<Panel>("EndPanel");
        _endTitle = GetNode<Label>("EndPanel/VBox/EndTitle");
        _endSubtitle = GetNode<Label>("EndPanel/VBox/EndSubtitle");
        _btnRetry = GetNode<Button>("EndPanel/VBox/BtnRetry");

        GetNode<Button>("PausePanel/VBox/BtnResume").Pressed += OnResumePressed;
        GetNode<Button>("PausePanel/VBox/BtnRestart").Pressed += OnRestartPressed;
        GetNode<Button>("PausePanel/VBox/BtnMainMenu").Pressed += OnMainMenuPressed;
        _btnRetry.Pressed += OnRestartPressed;
        GetNode<Button>("EndPanel/VBox/BtnMainMenu").Pressed += OnMainMenuPressed;

        _remainingSeconds = SunsetDurationSeconds;
        _sunsetBar.MaxValue = SunsetDurationSeconds;
        _sunsetBar.Value = SunsetDurationSeconds;

        _timerBox.Visible = false;
        _letterPanel.Visible = false;
        _pausePanel.Visible = false;
        _endPanel.Visible = false;
        _transitionRect.Visible = false;
        _vignettePanel.Modulate = new Color(1, 1, 1, 0);

        _promptLabel.Text = string.Empty;
        _feedbackLabel.Text = string.Empty;
        _objectiveLabel.Text = "INFORMASI TUJUAN\nMasuk ke gedung melalui pintu lobi";
        UpdateInventoryText(false, false);

        CallDeferred(MethodName.BindLevelNodes);
    }

    public override void _ExitTree()
    {
        if (_player is null)
        {
            return;
        }

        _player.PromptChanged -= OnPromptChanged;
        _player.FeedbackMessage -= OnFeedbackMessage;
        _player.InventoryUpdated -= UpdateInventoryText;
        _player.StageChanged -= OnStageChanged;
        _player.LabTaskCompleted -= OnLabTaskCompleted;
        _player.StaffTimerTriggered -= OnStaffTimerTriggered;
        _player.ClueLetterOpened -= OnClueLetterOpened;
        _player.ClueLetterClosed -= OnClueLetterClosed;
        _player.PauseToggled -= OnPauseToggled;
        _player.GameWon -= OnGameWon;
    }

    public override void _UnhandledInput(InputEvent inputEvent)
    {
        if (!EnableTestShortcutKeyT || _isGameEnded || inputEvent is not InputEventKey { Pressed: true, Echo: false, Keycode: Key.T })
        {
            return;
        }

        _isTimerRunning = true;
        _timerBox.Visible = true;
        _remainingSeconds = 12.0f;
        OnFeedbackMessage("[Mode Uji] Timer dipercepat ke 12 detik!");
    }

    public override void _Process(double delta)
    {
        float dt = (float)delta;

        if (_feedbackTimer > 0.0f)
        {
            _feedbackTimer -= dt;
            if (_feedbackTimer <= 0.0f)
            {
                _feedbackLabel.Text = string.Empty;
            }
        }

        if (_sleepFadeTimer > 0.0f)
        {
            _sleepFadeTimer -= dt;
            float alpha = _sleepFadeTimer > 1.2f ? 1.0f : Mathf.Clamp(_sleepFadeTimer / 1.2f, 0.0f, 1.0f);
            _transitionRect.Modulate = new Color(1, 1, 1, alpha);
            if (_sleepFadeTimer <= 0.0f)
            {
                _transitionRect.Visible = false;
            }
        }

        if (_winFadeTimer > 0.0f)
        {
            _winFadeTimer -= dt;
            float alpha = 1.0f - Mathf.Clamp(_winFadeTimer / 1.4f, 0.0f, 1.0f);
            _transitionRect.Modulate = new Color(1, 1, 1, alpha);
            if (_winFadeTimer <= 0.0f)
            {
                ShowEndScreen(isWin: true);
            }
        }

        if (_jumpscareTimer > 0.0f)
        {
            _jumpscareTimer -= dt;
            if (_playerCamera is not null)
            {
                _playerCamera.HOffset = (float)GD.RandRange(-0.045, 0.045);
                _playerCamera.VOffset = (float)GD.RandRange(-0.045, 0.045);
            }

            if (_jumpscareTimer <= 0.0f)
            {
                if (_playerCamera is not null)
                {
                    _playerCamera.HOffset = 0.0f;
                    _playerCamera.VOffset = 0.0f;
                }
                ShowEndScreen(isWin: false);
            }
            return;
        }

        if (!_isTimerRunning || _isGameEnded || (_player is not null && _player.IsPaused))
        {
            return;
        }

        _remainingSeconds = Mathf.Max(0.0f, _remainingSeconds - dt);
        _sunsetBar.Value = _remainingSeconds;

        if (_remainingSeconds <= CriticalTimeThreshold)
        {
            if (!_isCriticalActive)
            {
                _isCriticalActive = true;
                _audioManager?.SetCriticalTimerTicking(true);
            }

            float ratio = 1.0f - (_remainingSeconds / CriticalTimeThreshold);
            float pulse = Mathf.Sin(_remainingSeconds * 5.0f) * 0.05f;
            float vigAlpha = Mathf.Clamp(0.25f + ratio * 0.70f + pulse, 0.0f, 0.95f);
            _vignettePanel.Modulate = new Color(1, 1, 1, vigAlpha);
        }

        if (_remainingSeconds <= 0.0f)
        {
            TriggerGameOverSequence();
        }
    }

    private void BindLevelNodes()
    {
        Node? root = GetTree().CurrentScene;
        if (root is null)
        {
            return;
        }

        Node? tempHud = root.FindChild("TempPlaytestHud", recursive: true, owned: false);
        tempHud?.QueueFree();

        _player = root.FindChild("Player", recursive: true, owned: false) as PlayerController;
        _lightingManager = root.FindChild("LightingManager", recursive: true, owned: false) as LightingManager;

        if (_player is not null)
        {
            _playerCamera = _player.GetNodeOrNull<Camera3D>("Head/Camera3D");

            _player.PromptChanged += OnPromptChanged;
            _player.FeedbackMessage += OnFeedbackMessage;
            _player.InventoryUpdated += UpdateInventoryText;
            _player.StageChanged += OnStageChanged;
            _player.LabTaskCompleted += OnLabTaskCompleted;
            _player.StaffTimerTriggered += OnStaffTimerTriggered;
            _player.ClueLetterOpened += OnClueLetterOpened;
            _player.ClueLetterClosed += OnClueLetterClosed;
            _player.PauseToggled += OnPauseToggled;
            _player.GameWon += OnGameWon;
        }
    }

    private void OnPromptChanged(string promptText) => _promptLabel.Text = promptText;

    private void OnFeedbackMessage(string message)
    {
        _feedbackLabel.Text = message;
        _feedbackTimer = 4.2f;
    }

    private void OnStageChanged(int newStage, string objectiveText)
    {
        _objectiveLabel.Text = $"INFORMASI TUJUAN\n{objectiveText}";
    }

    private void OnLabTaskCompleted()
    {
        _transitionRect.Color = new Color(0.02f, 0.02f, 0.03f, 1.0f);
        _transitionRect.Modulate = new Color(1, 1, 1, 1);
        _transitionLabel.Text = "Kamu mulai mengerjakan tugas di Lab Komputer...\nTanpa terasa kelelahan dan tertidur hingga senja menjelang malam.";
        _transitionRect.Visible = true;
        _sleepFadeTimer = 3.6f;
    }

    private void OnStaffTimerTriggered()
    {
        if (_isTimerRunning)
        {
            return;
        }

        _isTimerRunning = true;
        _timerBox.Visible = true;
    }

    private void OnClueLetterOpened(string title, string body)
    {
        _letterTitle.Text = title;
        _letterBody.Text = body;
        _letterPanel.Visible = true;
    }

    private void OnClueLetterClosed() => _letterPanel.Visible = false;

    private void OnPauseToggled(bool isPaused)
    {
        if (_isGameEnded)
        {
            return;
        }
        _pausePanel.Visible = isPaused;
    }

    private void OnGameWon()
    {
        if (_isGameEnded)
        {
            return;
        }

        _isGameEnded = true;
        _isTimerRunning = false;
        _audioManager?.StopAllBackgroundLoops();

        _hudRoot.Visible = false;
        _letterPanel.Visible = false;
        _pausePanel.Visible = false;
        _vignettePanel.Visible = false;

        _transitionRect.Color = new Color(0.98f, 0.98f, 0.96f, 1.0f);
        _transitionRect.Modulate = new Color(1, 1, 1, 0);
        _transitionLabel.Text = string.Empty;
        _transitionRect.Visible = true;
        _winFadeTimer = 1.4f;
    }

    private void TriggerGameOverSequence()
    {
        if (_isGameEnded)
        {
            return;
        }

        _isGameEnded = true;
        _isTimerRunning = false;

        _hudRoot.Visible = false;
        _letterPanel.Visible = false;
        _pausePanel.Visible = false;

        if (_player is not null)
        {
            _player.SetPhysicsProcess(false);
            _player.SetProcessUnhandledInput(false);
        }

        _lightingManager?.ApplyBlackoutMode();
        _audioManager?.PlayJumpscare();

        SpawnGhostInFrontOfCamera();
        _jumpscareTimer = 2.3f;
    }

    private void SpawnGhostInFrontOfCamera()
    {
        if (GhostModelScene is null || _playerCamera is null || GetTree().CurrentScene is null)
        {
            return;
        }

        if (GhostModelScene.Instantiate() is not Node3D ghost)
        {
            return;
        }

        GetTree().CurrentScene.AddChild(ghost);

        Vector3 camPos = _playerCamera.GlobalPosition;
        Vector3 forward = -_playerCamera.GlobalTransform.Basis.Z;
        forward.Y = 0.0f;
        forward = forward.LengthSquared() > 0.001f ? forward.Normalized() : Vector3.Forward;

        Vector3 spawnPos = camPos + forward * 1.15f;
        spawnPos.Y = camPos.Y - 1.80f;
        ghost.GlobalPosition = spawnPos;

        ghost.LookAt(new Vector3(camPos.X, ghost.GlobalPosition.Y, camPos.Z), Vector3.Up, useModelFront: true);
    }

    private void ShowEndScreen(bool isWin)
    {
        Input.MouseMode = Input.MouseModeEnum.Visible;

        if (isWin)
        {
            int mins = (int)(_remainingSeconds / 60.0f);
            int secs = (int)(_remainingSeconds % 60.0f);
            _endTitle.Text = "BERHASIL KELUAR!";
            _endSubtitle.Text = $"Kamu berhasil keluar gedung sebelum malam tiba!\nSisa waktu senja: {mins:00}:{secs:00}";
            _btnRetry.Text = "Main Lagi";
        }
        else
        {
            _transitionRect.Color = new Color(0.02f, 0.01f, 0.02f, 0.92f);
            _transitionRect.Modulate = new Color(1, 1, 1, 1);
            _transitionLabel.Text = string.Empty;
            _transitionRect.Visible = true;

            _endTitle.Text = "GAME OVER";
            _endSubtitle.Text = "Waktu senja habis (00:00).\nKamu tertangkap makhluk penunggu gedung jurusan.";
            _btnRetry.Text = "Coba Lagi";
        }

        _endPanel.Visible = true;
    }

    private void UpdateInventoryText(bool hasAccessCard, bool hasLobbyKey)
    {
        string card = hasAccessCard ? "1/1" : "0/1";
        string key = hasLobbyKey ? "1/1" : "0/1";
        _inventoryLabel.Text = $"Kartu Akses: {card}  |  Kunci Lobi: {key}";
    }

    private void OnResumePressed() => _player?.TogglePauseMode();

    private void OnRestartPressed()
    {
        GetTree().Paused = false;
        GetTree().ReloadCurrentScene();
    }

    private void OnMainMenuPressed()
    {
        GetTree().Paused = false;
        if (ResourceLoader.Exists(MainMenuScenePath))
        {
            GetTree().ChangeSceneToFile(MainMenuScenePath);
        }
    }
}