#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi pengambilan item kunci Modul 3:
/// - Kartu Akses Ruang Staf (P-02, Level 2)
/// - Kunci Lobi Utama (P-01, Level 3)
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

    [Signal] public delegate void ItemPickedUpEventHandler(ItemKind kind);

    private bool _collected;

    public string GetInteractionPrompt()
    {
        if (_collected)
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
        if (_collected)
        {
            return;
        }

        _collected = true;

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
}
