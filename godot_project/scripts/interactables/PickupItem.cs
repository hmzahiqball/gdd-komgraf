#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi pengambilan item kunci Modul 3:
/// - Kartu Akses Ruang Staf (P-02, Level 2 — tersembunyi hingga Surat Petunjuk dibaca)
/// - Kunci Lobi Utama (P-01, Level 3 — memicu klimaks lampu lorong berkedip)
/// </summary>
public partial class PickupItem : StaticBody3D, IInteractable
{
    public enum ItemKind
    {
        AccessCard,
        LobbyKey,
    }

    [Export] public ItemKind Kind { get; set; } = ItemKind.AccessCard;
    [Export] public string PromptLabel { get; set; } = string.Empty;
    [Export] public bool StartsHidden { get; set; } = false;

    [Signal] public delegate void ItemPickedUpEventHandler(ItemKind kind);
    [Signal] public delegate void ItemRevealedEventHandler(ItemKind kind);

    private bool _collected;
    private bool _isAvailable = true;
    private CollisionShape3D? _collisionShape;

    public override void _Ready()
    {
        _collisionShape = GetNodeOrNull<CollisionShape3D>("CollisionShape3D");

        if (StartsHidden)
        {
            SetAvailable(false);
        }
    }

    public void RevealItem()
    {
        if (_collected || _isAvailable)
        {
            return;
        }

        SetAvailable(true);
        EmitSignal(SignalName.ItemRevealed, (int)Kind);
    }

    public string GetInteractionPrompt()
    {
        if (_collected || !_isAvailable)
        {
            return string.Empty;
        }

        if (!string.IsNullOrWhiteSpace(PromptLabel))
        {
            return PromptLabel;
        }

        return Kind == ItemKind.AccessCard
            ? "[E] Ambil Kartu Akses"
            : "[E] Ambil Kunci Lobi Utama";
    }

    public void Interact(PlayerController player)
    {
        if (_collected || !_isAvailable)
        {
            return;
        }

        _collected = true;
        player.RequestInteractionSfx("item_pickup");

        if (Kind == ItemKind.AccessCard)
        {
            player.GiveAccessCard();
        }
        else
        {
            player.GiveLobbyKey();
        }

        EmitSignal(SignalName.ItemPickedUp, (int)Kind);
        QueueFree();
    }

    private void SetAvailable(bool available)
    {
        _isAvailable = available;
        Visible = available;
        if (_collisionShape is not null)
        {
            _collisionShape.SetDeferred(CollisionShape3D.PropertyName.Disabled, !available);
        }
    }
}
