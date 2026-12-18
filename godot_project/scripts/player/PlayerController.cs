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

    [Signal] public delegate void PromptChangedEventHandler(string promptText);
    [Signal] public delegate void FeedbackMessageEventHandler(string message);
    [Signal] public delegate void InventoryUpdatedEventHandler(bool hasAccessCard, bool hasLobbyKey);
    [Signal] public delegate void PauseToggledEventHandler(bool isPaused);

    public bool HasReadClueLetter { get; private set; }
    public bool HasAccessCard { get; private set; }
    public bool HasLobbyKey { get; private set; }
    public bool IsPaused { get; private set; }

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
        if (IsPaused)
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

    public void MarkClueLetterRead()
    {
        HasReadClueLetter = true;
    }

    public void GiveAccessCard()
    {
        HasAccessCard = true;
        EmitSignal(SignalName.InventoryUpdated, HasAccessCard, HasLobbyKey);
        ShowFeedback("Kartu Akses Ruang Staf diambil (1/1).");
    }

    public void GiveLobbyKey()
    {
        HasLobbyKey = true;
        EmitSignal(SignalName.InventoryUpdated, HasAccessCard, HasLobbyKey);
        ShowFeedback("Kunci Lobi Utama diambil (1/1). Segera kembali ke Pintu Lobi Utama!");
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
        string nextPrompt = _currentInteractable?.GetInteractionPrompt() ?? string.Empty;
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
