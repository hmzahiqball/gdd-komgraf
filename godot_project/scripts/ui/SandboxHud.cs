#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.UI;

/// <summary>
/// HUD minimal sementara khusus untuk scene uji sandbox_putra.tscn
/// (memverifikasi crosshair, prompt RayCast3D [E], umpan balik, dan inventaris Modul 2 & 3
/// sebelum HUD final dari Rafi digabungkan).
/// </summary>
public partial class SandboxHud : CanvasLayer
{
    [Export] public NodePath? PlayerPath { get; set; }

    private Label _promptLabel = null!;
    private Label _feedbackLabel = null!;
    private Label _inventoryLabel = null!;
    private double _feedbackTimer;

    public override void _Ready()
    {
        _promptLabel = GetNode<Label>("PromptLabel");
        _feedbackLabel = GetNode<Label>("FeedbackLabel");
        _inventoryLabel = GetNode<Label>("InventoryLabel");

        _promptLabel.Text = string.Empty;
        _feedbackLabel.Text = "Sandbox Uji Putra — WASD gerak, Shift lari, Spasi lompat, E interaksi, Esc jeda.";
        _feedbackTimer = 6.0;
        UpdateInventoryText(false, false);

        if (PlayerPath is not null && !PlayerPath.IsEmpty)
        {
            PlayerController? player = GetNodeOrNull<PlayerController>(PlayerPath);
            if (player is not null)
            {
                player.PromptChanged += OnPromptChanged;
                player.FeedbackMessage += OnFeedbackMessage;
                player.InventoryUpdated += UpdateInventoryText;
            }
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

    private void OnPromptChanged(string promptText)
    {
        _promptLabel.Text = promptText;
    }

    private void OnFeedbackMessage(string message)
    {
        _feedbackLabel.Text = message;
        _feedbackTimer = 4.0;
    }

    private void UpdateInventoryText(bool hasAccessCard, bool hasLobbyKey)
    {
        string cardStatus = hasAccessCard ? "1/1" : "0/1";
        string keyStatus = hasLobbyKey ? "1/1" : "0/1";
        _inventoryLabel.Text = $"Kartu Akses: {cardStatus}  |  Kunci Lobi: {keyStatus}";
    }
}
