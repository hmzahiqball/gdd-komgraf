#nullable enable
using Godot;
using LorongSenja.Interactables;

namespace LorongSenja.Player;

/// <summary>
/// Pengendali gerak first-person (Modul 2) dan deteksi interaksi RayCast3D (Modul 3)
/// untuk permainan Lorong Senja — Bagian Putra Suyapratama (251511056).
/// </summary>
public partial class PlayerController : CharacterBody3D
{
    public enum GameStage
    {
        Level1Day = 1,
        Level2Sunset = 2,
        Level3StaffAndEscape = 3,
    }

    [ExportGroup("Gerak (Modul 2)")]
    [Export] public float WalkSpeed { get; set; } = 4.0f;
    [Export] public float SprintSpeed { get; set; } = 6.8f;
    [Export] public float JumpVelocity { get; set; } = 4.5f;
    [Export] public float Gravity { get; set; } = 9.8f;

    [ExportGroup("Kamera Orang Pertama")]
    [Export] public float MouseSensitivity { get; set; } = 0.0025f;
    [Export] public float MaxPitchDegrees { get; set; } = 85.0f;

    [ExportGroup("Interaksi RayCast3D (Modul 3)")]
    [Export] public float InteractionRange { get; set; } = 2.5f;

    // Signal inti HUD & LightingManager (jangan ubah tanda tangan InventoryUpdated)
    [Signal] public delegate void PromptChangedEventHandler(string promptText);
    [Signal] public delegate void FeedbackMessageEventHandler(string message);
    [Signal] public delegate void InventoryUpdatedEventHandler(bool hasAccessCard, bool hasLobbyKey);
    [Signal] public delegate void PauseToggledEventHandler(bool isPaused);

    // Signal alur level, overlay surat, timer senja, menang, dan SFX (siap dihubungkan ke UI & Audio Rafi)
    [Signal] public delegate void StageChangedEventHandler(int newStage, string objectiveText);
    [Signal] public delegate void LabTaskCompletedEventHandler();
    [Signal] public delegate void StaffTimerTriggeredEventHandler();
    [Signal] public delegate void ClueLetterOpenedEventHandler(string title, string body);
    [Signal] public delegate void ClueLetterClosedEventHandler();
    [Signal] public delegate void GameWonEventHandler();
    [Signal] public delegate void InteractionAudioRequestedEventHandler(string sfxKey);

    public GameStage CurrentStage { get; private set; } = GameStage.Level1Day;
    public bool HasCompletedLabTask { get; private set; }
    public bool HasCheckedLockedLobbyDoor { get; private set; }
    public bool HasTriggeredStaffTimer { get; private set; }
    public bool HasReadClueLetter { get; private set; }
    public bool HasAccessCard { get; private set; }
    public bool HasLobbyKey { get; private set; }
    public bool IsClueLetterOpen { get; private set; }
    public bool IsPaused { get; private set; }
    public bool HasWon { get; private set; }

    private Node3D _head = null!;
    private Camera3D _camera = null!;
    private RayCast3D _interactionRay = null!;
    private IInteractable? _currentInteractable;
    private string _lastPrompt = string.Empty;

    public override void _Ready()
    {
        _head = GetNode<Node3D>("Head");
        _camera = GetNode<Camera3D>("Head/Camera3D");
        _interactionRay = GetNode<RayCast3D>("Head/Camera3D/InteractionRay");

        _interactionRay.TargetPosition = new Vector3(0.0f, 0.0f, -InteractionRange);
        FloorMaxAngle = Mathf.DegToRad(45.0f);

        Input.MouseMode = Input.MouseModeEnum.Captured;
    }

    public override void _UnhandledInput(InputEvent inputEvent)
    {
        if (HasWon)
        {
            return;
        }

        // Sesuai GDD Modul 2: tombol E atau Esc menutup overlay Surat Petunjuk yang sedang tampil
        if (IsClueLetterOpen)
        {
            if (inputEvent.IsActionPressed("interact") || inputEvent.IsActionPressed("pause"))
            {
                CloseClueLetter();
                GetViewport().SetInputAsHandled();
            }
            return;
        }

        if (inputEvent.IsActionPressed("pause"))
        {
            TogglePauseMode();
            return;
        }

        if (IsPaused)
        {
            return;
        }

        if (inputEvent is InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.Left })
        {
            Input.MouseMode = Input.MouseModeEnum.Captured;
        }

        if (Input.MouseMode == Input.MouseModeEnum.Captured && inputEvent is InputEventMouseMotion motion)
        {
            RotateY(-motion.Relative.X * MouseSensitivity);
            float maxPitchRad = Mathf.DegToRad(MaxPitchDegrees);
            float nextPitch = Mathf.Clamp(_head.Rotation.X - motion.Relative.Y * MouseSensitivity, -maxPitchRad, maxPitchRad);
            _head.Rotation = new Vector3(nextPitch, 0.0f, 0.0f);
        }

        if (inputEvent.IsActionPressed("interact") && _currentInteractable is not null)
        {
            _currentInteractable.Interact(this);
            RefreshInteractionPrompt();
        }
    }

    public override void _PhysicsProcess(double delta)
    {
        if (IsPaused || IsClueLetterOpen || HasWon)
        {
            return;
        }

        float dt = (float)delta;
        Vector3 velocity = Velocity;

        if (!IsOnFloor())
        {
            velocity.Y -= Gravity * dt;
        }
        else if (Input.IsActionJustPressed("jump"))
        {
            velocity.Y = JumpVelocity;
        }

        Vector2 inputDir = Input.GetVector("move_left", "move_right", "move_forward", "move_backward");
        Vector3 moveDir = (Transform.Basis * new Vector3(inputDir.X, 0.0f, inputDir.Y)).Normalized();

        bool isSprinting = Input.IsActionPressed("sprint") && inputDir.Y < 0.0f;
        float activeSpeed = isSprinting ? SprintSpeed : WalkSpeed;

        if (moveDir != Vector3.Zero)
        {
            velocity.X = moveDir.X * activeSpeed;
            velocity.Z = moveDir.Z * activeSpeed;
        }
        else
        {
            velocity.X = Mathf.MoveToward(velocity.X, 0.0f, activeSpeed);
            velocity.Z = Mathf.MoveToward(velocity.Z, 0.0f, activeSpeed);
        }

        Velocity = velocity;
        MoveAndSlide();

        UpdateInteractionTarget();
    }

    public void TogglePauseMode()
    {
        IsPaused = !IsPaused;
        Input.MouseMode = IsPaused ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
        EmitSignal(SignalName.PauseToggled, IsPaused);
    }

    public void ShowFeedback(string message)
    {
        EmitSignal(SignalName.FeedbackMessage, message);
    }

    public void RequestInteractionSfx(string sfxKey)
    {
        if (!string.IsNullOrWhiteSpace(sfxKey))
        {
            EmitSignal(SignalName.InteractionAudioRequested, sfxKey);
        }
    }

    public void CompleteLabTask()
    {
        if (HasCompletedLabTask)
        {
            return;
        }

        HasCompletedLabTask = true;
        CurrentStage = GameStage.Level2Sunset;
        EmitSignal(SignalName.LabTaskCompleted);
        EmitSignal(SignalName.StageChanged, (int)CurrentStage, "Keluar melalui pintu lobi.");
    }

    public void NotifyLobbyDoorCheckedLocked()
    {
        if (HasCheckedLockedLobbyDoor || HasTriggeredStaffTimer || CurrentStage != GameStage.Level2Sunset)
        {
            return;
        }

        HasCheckedLockedLobbyDoor = true;
        EmitSignal(SignalName.StageChanged, (int)CurrentStage, "Pintu Lobi terkunci! Periksa Pintu Ruang Staf di ujung utara lorong.");
    }

    public void TriggerStaffTimer()
    {
        if (HasTriggeredStaffTimer || CurrentStage == GameStage.Level1Day)
        {
            return;
        }

        HasTriggeredStaffTimer = true;
        EmitSignal(SignalName.StaffTimerTriggered);
        EmitSignal(SignalName.StageChanged, (int)CurrentStage, "Cari petunjuk kartu akses pada loker di ruang kelas terbuka (R-102 s.d. R-105).");
    }

    public void AdvanceToLevel3()
    {
        if (CurrentStage == GameStage.Level3StaffAndEscape)
        {
            return;
        }

        CurrentStage = GameStage.Level3StaffAndEscape;
        EmitSignal(SignalName.StageChanged, (int)CurrentStage, "Ambil Kunci Lobi Utama di atas meja berlampu Ruang Staf.");
    }

    public void OpenClueLetter(string title, string body)
    {
        OpenReadingOverlay(title, body, isClueLetter: true);
    }

    public void OpenReadingOverlay(string title, string body, bool isClueLetter)
    {
        if (isClueLetter)
        {
            HasReadClueLetter = true;
        }

        IsClueLetterOpen = true;
        _lastPrompt = string.Empty;
        EmitSignal(SignalName.PromptChanged, string.Empty);
        EmitSignal(SignalName.ClueLetterOpened, title, body);
    }

    public void CloseClueLetter()
    {
        if (!IsClueLetterOpen)
        {
            return;
        }

        IsClueLetterOpen = false;
        EmitSignal(SignalName.ClueLetterClosed);
        RefreshInteractionPrompt();
    }

    public void MarkClueLetterRead()
    {
        HasReadClueLetter = true;
    }

    public void GiveAccessCard()
    {
        HasAccessCard = true;
        EmitSignal(SignalName.InventoryUpdated, HasAccessCard, HasLobbyKey);
        ShowFeedback("Kartu Akses Ruang Staf diambil (1/1).");
        EmitSignal(SignalName.StageChanged, (int)CurrentStage, "Gunakan Kartu Akses pada Panel Pintu Ruang Staf.");
    }

    public void GiveLobbyKey()
    {
        HasLobbyKey = true;
        EmitSignal(SignalName.InventoryUpdated, HasAccessCard, HasLobbyKey);
        ShowFeedback("Kunci Lobi Utama diambil (1/1). Segera kembali ke Pintu Lobi Utama!");
        EmitSignal(SignalName.StageChanged, (int)CurrentStage, "Berlari kembali dan buka Pintu Lobi Utama sebelum waktu habis!");
    }

    public void TriggerWin()
    {
        if (HasWon)
        {
            return;
        }

        HasWon = true;
        _lastPrompt = string.Empty;
        EmitSignal(SignalName.PromptChanged, string.Empty);
        Input.MouseMode = Input.MouseModeEnum.Visible;
        EmitSignal(SignalName.GameWon);
    }

    private void UpdateInteractionTarget()
    {
        _currentInteractable = null;

        if (_interactionRay.IsColliding())
        {
            GodotObject? collider = _interactionRay.GetCollider();
            _currentInteractable = ResolveInteractable(collider);
        }

        RefreshInteractionPrompt();
    }

    private void RefreshInteractionPrompt()
    {
        string nextPrompt = IsClueLetterOpen ? string.Empty : (_currentInteractable?.GetInteractionPrompt() ?? string.Empty);
        if (nextPrompt != _lastPrompt)
        {
            _lastPrompt = nextPrompt;
            EmitSignal(SignalName.PromptChanged, nextPrompt);
        }
    }

    private static IInteractable? ResolveInteractable(GodotObject? collider)
    {
        if (collider is IInteractable direct)
        {
            return direct;
        }

        if (collider is Node node)
        {
            Node? current = node.GetParent();
            while (current is not null)
            {
                if (current is IInteractable parentInteractable)
                {
                    return parentInteractable;
                }
                current = current.GetParent();
            }
        }

        return null;
    }
}
