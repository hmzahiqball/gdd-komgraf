#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.UI;

/// <summary>
/// HUD minimal sementara untuk pengujian mandiri Modul 2 & 3 (sebelum HUD final Rafi digabungkan).
/// Menampilkan crosshair, objektif tahap aktif, prompt RayCast3D [E], umpan balik,
/// status inventaris, status pemicu timer, overlay Surat Petunjuk, dan banner Menang.
/// </summary>
public partial class SandboxHud : CanvasLayer
{
    [Export] public NodePath? PlayerPath { get; set; }

    private Label _promptLabel = null!;
    private Label _feedbackLabel = null!;
    private Label _inventoryLabel = null!;
    private Label _objectiveLabel = null!;
    private PanelContainer _letterPanel = null!;
    private Label _letterTitleLabel = null!;
    private Label _letterBodyLabel = null!;
    private double _feedbackTimer;

    public override void _Ready()
    {
        EnsureUiNodes();

        _promptLabel.Text = string.Empty;
        _objectiveLabel.Text = "Tujuan: Masuk ke gedung melalui Pintu Lobi menuju Lab Komputer (R-101).";
        _feedbackLabel.Text = "Uji Modul 2 & 3 — WASD gerak, Shift lari, Spasi lompat, E interaksi, Esc jeda.";
        _feedbackTimer = 6.0;
        _letterPanel.Visible = false;
        UpdateInventoryText(false, false);

        PlayerController? player = ResolvePlayer();
        if (player is not null)
        {
            player.PromptChanged += OnPromptChanged;
            player.FeedbackMessage += OnFeedbackMessage;
            player.InventoryUpdated += UpdateInventoryText;
            player.StageChanged += OnStageChanged;
            player.StaffTimerTriggered += OnStaffTimerTriggered;
            player.ClueLetterOpened += OnClueLetterOpened;
            player.ClueLetterClosed += OnClueLetterClosed;
            player.GameWon += OnGameWon;
        }
    }

    public override void _Process(double delta)
    {
        if (_feedbackTimer > 0.0)
        {
            _feedbackTimer -= delta;
            if (_feedbackTimer <= 0.0)
            {
                _feedbackLabel.Text = string.Empty;
            }
        }
    }

    private PlayerController? ResolvePlayer()
    {
        if (PlayerPath is not null && !PlayerPath.IsEmpty)
        {
            PlayerController? explicitPlayer = GetNodeOrNull<PlayerController>(PlayerPath);
            if (explicitPlayer is not null)
            {
                return explicitPlayer;
            }
        }

        return GetTree().CurrentScene?.FindChild("Player", recursive: true, owned: false) as PlayerController;
    }

    private void EnsureUiNodes()
    {
        if (GetNodeOrNull<Label>("Crosshair") is null)
        {
            Label crosshair = new()
            {
                Name = "Crosshair",
                Text = "+",
                HorizontalAlignment = HorizontalAlignment.Center,
                VerticalAlignment = VerticalAlignment.Center,
            };
            crosshair.SetAnchorsPreset(Control.LayoutPreset.Center);
            crosshair.OffsetLeft = -10;
            crosshair.OffsetTop = -14;
            crosshair.OffsetRight = 10;
            crosshair.OffsetBottom = 14;
            AddChild(crosshair);
        }

        _promptLabel = GetNodeOrNull<Label>("PromptLabel") ?? CreateAnchoredLabel(
            "PromptLabel", Control.LayoutPreset.CenterBottom, -260, -108, 260, -72, HorizontalAlignment.Center);

        _feedbackLabel = GetNodeOrNull<Label>("FeedbackLabel") ?? CreateAnchoredLabel(
            "FeedbackLabel", Control.LayoutPreset.CenterBottom, -420, -68, 420, -24, HorizontalAlignment.Center);

        _inventoryLabel = GetNodeOrNull<Label>("InventoryLabel") ?? CreateAnchoredLabel(
            "InventoryLabel", Control.LayoutPreset.TopRight, -380, 16, -20, 48, HorizontalAlignment.Right);

        _objectiveLabel = GetNodeOrNull<Label>("ObjectiveLabel") ?? CreateAnchoredLabel(
            "ObjectiveLabel", Control.LayoutPreset.TopLeft, 20, 16, 620, 56, HorizontalAlignment.Left);

        _letterPanel = new PanelContainer
        {
            Name = "ClueLetterOverlay",
            Visible = false,
        };
        _letterPanel.SetAnchorsPreset(Control.LayoutPreset.Center);
        _letterPanel.OffsetLeft = -260;
        _letterPanel.OffsetTop = -120;
        _letterPanel.OffsetRight = 260;
        _letterPanel.OffsetBottom = 120;

        MarginContainer margin = new();
        margin.AddThemeConstantOverride("margin_left", 24);
        margin.AddThemeConstantOverride("margin_top", 20);
        margin.AddThemeConstantOverride("margin_right", 24);
        margin.AddThemeConstantOverride("margin_bottom", 20);
        _letterPanel.AddChild(margin);

        VBoxContainer vbox = new();
        vbox.AddThemeConstantOverride("separation", 12);
        margin.AddChild(vbox);

        _letterTitleLabel = new Label
        {
            HorizontalAlignment = HorizontalAlignment.Center,
        };
        _letterBodyLabel = new Label
        {
            AutowrapMode = TextServer.AutowrapMode.WordSmart,
            HorizontalAlignment = HorizontalAlignment.Center,
        };
        vbox.AddChild(_letterTitleLabel);
        vbox.AddChild(_letterBodyLabel);
        AddChild(_letterPanel);
    }

    private Label CreateAnchoredLabel(
        string name,
        Control.LayoutPreset preset,
        float left,
        float top,
        float right,
        float bottom,
        HorizontalAlignment alignment)
    {
        Label label = new()
        {
            Name = name,
            HorizontalAlignment = alignment,
            VerticalAlignment = VerticalAlignment.Center,
            AutowrapMode = TextServer.AutowrapMode.WordSmart,
        };
        label.SetAnchorsPreset(preset);
        label.OffsetLeft = left;
        label.OffsetTop = top;
        label.OffsetRight = right;
        label.OffsetBottom = bottom;
        AddChild(label);
        return label;
    }

    private void OnPromptChanged(string promptText)
    {
        _promptLabel.Text = promptText;
    }

    private void OnFeedbackMessage(string message)
    {
        _feedbackLabel.Text = message;
        _feedbackTimer = 4.5;
    }

    private void OnStageChanged(int newStage, string objectiveText)
    {
        _objectiveLabel.Text = $"Level {newStage} — {objectiveText}";
    }

    private void OnStaffTimerTriggered()
    {
        OnFeedbackMessage("Timer Senja 7 menit dimulai! Periksa loker di ruang kelas terbuka.");
    }

    private void OnClueLetterOpened(string title, string body)
    {
        _letterTitleLabel.Text = title;
        _letterBodyLabel.Text = body;
        _letterPanel.Visible = true;
    }

    private void OnClueLetterClosed()
    {
        _letterPanel.Visible = false;
    }

    private void OnGameWon()
    {
        _letterTitleLabel.Text = "SELAMAT — BERHASIL KELUAR!";
        _letterBodyLabel.Text = "Kamu berhasil membuka Pintu Lobi Utama sebelum malam tiba.\n(Tampilan Layar Putih / Menang final akan disambungkan dengan UI Rafi).";
        _letterPanel.Visible = true;
    }

    private void UpdateInventoryText(bool hasAccessCard, bool hasLobbyKey)
    {
        string cardStatus = hasAccessCard ? "1/1" : "0/1";
        string keyStatus = hasLobbyKey ? "1/1" : "0/1";
        _inventoryLabel.Text = $"Kartu Akses: {cardStatus}  |  Kunci Lobi: {keyStatus}";
    }
}
