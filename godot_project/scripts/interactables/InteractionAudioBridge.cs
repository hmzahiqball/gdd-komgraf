#nullable enable
using System.Collections.Generic;
using Godot;
using LorongSenja.Environment;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Jembatan sementara integrasi audio CC0 milik Rafi (Modul 4) ke signal PlayerController (Modul 2-3)
/// dan LightingManager (Modul 1) agar suara latar senja, langkah 3 permukaan (rumput/keramik/kayu),
/// dan SFX interaksi langsung berfungsi pada main sebelum AudioManager final Rafi digabungkan.
/// </summary>
public partial class InteractionAudioBridge : Node3D
{
    [Export] public NodePath? PlayerPath { get; set; }
    [Export] public NodePath? LightingManagerPath { get; set; }
    [Export] public float AmbienceVolumeDb { get; set; } = -20.0f;
    [Export] public float FootstepVolumeDb { get; set; } = -8.0f;
    [Export] public float SfxVolumeDb { get; set; } = -4.0f;
    [Export] public float WalkStepInterval { get; set; } = 0.50f;
    [Export] public float SprintStepInterval { get; set; } = 0.34f;

    private PlayerController? _player;
    private LightingManager? _lightingManager;
    private AudioStreamPlayer _ambiencePlayer = null!;
    private AudioStreamPlayer _climaxLoopPlayer = null!;
    private AudioStreamPlayer _sfxPlayer = null!;
    private AudioStreamPlayer _footstepPlayer = null!;

    private readonly Dictionary<string, AudioStream?> _sfxStreams = new();
    private AudioStream? _ambienceSenja;
    private AudioStream? _climaxFlicker;
    private AudioStream? _jumpscare;
    private AudioStream? _stepGrass;
    private AudioStream? _stepStone;
    private AudioStream? _stepWood;

    private double _stepTimer;

    public override void _Ready()
    {
        _player = ResolveNode<PlayerController>(PlayerPath, "Player");
        _lightingManager = ResolveNode<LightingManager>(LightingManagerPath, "LightingManager");

        _ambiencePlayer = CreatePlayer("AmbiencePlayer", AmbienceVolumeDb);
        _climaxLoopPlayer = CreatePlayer("ClimaxLoopPlayer", -10.0f);
        _sfxPlayer = CreatePlayer("SfxPlayer", SfxVolumeDb);
        _footstepPlayer = CreatePlayer("FootstepPlayer", FootstepVolumeDb);

        LoadAudioResources();

        if (_player is not null)
        {
            _player.InteractionAudioRequested += OnInteractionAudioRequested;
            _player.GameWon += OnGameWon;
        }

        if (_lightingManager is not null)
        {
            _lightingManager.PhaseChanged += OnLightingPhaseChanged;
        }
    }

    public override void _ExitTree()
    {
        if (_player is not null)
        {
            _player.InteractionAudioRequested -= OnInteractionAudioRequested;
            _player.GameWon -= OnGameWon;
        }

        if (_lightingManager is not null)
        {
            _lightingManager.PhaseChanged -= OnLightingPhaseChanged;
        }
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_player is null || _player.IsPaused || _player.IsClueLetterOpen || _player.HasWon)
        {
            return;
        }

        Vector3 horizVel = new(_player.Velocity.X, 0.0f, _player.Velocity.Z);
        float speed = horizVel.Length();
        if (!_player.IsOnFloor() || speed < 0.8f)
        {
            _stepTimer = 0.0;
            return;
        }

        _stepTimer -= delta;
        if (_stepTimer > 0.0)
        {
            return;
        }

        bool sprinting = speed > (_player.WalkSpeed + 1.0f);
        _stepTimer = sprinting ? SprintStepInterval : WalkStepInterval;
        PlaySurfaceFootstep();
    }

    private AudioStreamPlayer CreatePlayer(string name, float volumeDb)
    {
        AudioStreamPlayer player = new()
        {
            Name = name,
            VolumeDb = volumeDb,
        };
        AddChild(player);
        return player;
    }

    private void LoadAudioResources()
    {
        _ambienceSenja = LoadOptional("res://assets/audio/ambience/ambience_senja.wav");
        _climaxFlicker = LoadOptional("res://assets/audio/sfx/light_flicer.wav");
        _jumpscare = LoadOptional("res://assets/audio/sfx/jumpscare.wav");

        _stepGrass = LoadOptional("res://assets/audio/footsteps/footstep_grass.ogg");
        _stepStone = LoadOptional("res://assets/audio/footsteps/footstep_rock.ogg");
        _stepWood = LoadOptional("res://assets/audio/footsteps/footstep_wood.ogg");

        AudioStream? doorOpen = LoadOptional("res://assets/audio/sfx/door_open.ogg");
        AudioStream? doorLocked = LoadOptional("res://assets/audio/sfx/door_locked.ogg");
        AudioStream? lockerOpen = LoadOptional("res://assets/audio/sfx/locker_open.ogg");
        AudioStream? paperNote = LoadOptional("res://assets/audio/sfx/paper_note.ogg");
        AudioStream? cardBeep = LoadOptional("res://assets/audio/sfx/card_beep.ogg");
        AudioStream? itemPickup = LoadOptional("res://assets/audio/sfx/item_pickup.ogg");

        _sfxStreams["door_open"] = doorOpen;
        _sfxStreams["door_locked"] = doorLocked;
        _sfxStreams["locker_open"] = lockerOpen;
        _sfxStreams["locker_close"] = lockerOpen;
        _sfxStreams["paper_letter"] = paperNote;
        _sfxStreams["card_denied"] = cardBeep;
        _sfxStreams["card_granted"] = cardBeep;
        _sfxStreams["lamp_toggle"] = cardBeep;
        _sfxStreams["computer_use"] = cardBeep;
        _sfxStreams["item_pickup"] = itemPickup;
    }

    private static AudioStream? LoadOptional(string resPath)
    {
        return ResourceLoader.Exists(resPath) ? ResourceLoader.Load<AudioStream>(resPath) : null;
    }

    private void OnInteractionAudioRequested(string sfxKey)
    {
        if (!_sfxStreams.TryGetValue(sfxKey, out AudioStream? stream) || stream is null)
        {
            return;
        }

        _sfxPlayer.Stream = stream;
        _sfxPlayer.PitchScale = sfxKey == "card_denied" ? 0.78f : 1.0f;
        _sfxPlayer.Play();
    }

    private void OnLightingPhaseChanged(LightingManager.LightingPhase newPhase)
    {
        switch (newPhase)
        {
            case LightingManager.LightingPhase.Day:
                _ambiencePlayer.Stop();
                _climaxLoopPlayer.Stop();
                break;

            case LightingManager.LightingPhase.Sunset:
                StartLooping(_ambiencePlayer, _ambienceSenja);
                _climaxLoopPlayer.Stop();
                break;

            case LightingManager.LightingPhase.Climax:
                StartLooping(_ambiencePlayer, _ambienceSenja);
                StartLooping(_climaxLoopPlayer, _climaxFlicker);
                break;

            case LightingManager.LightingPhase.Blackout:
                _climaxLoopPlayer.Stop();
                if (_jumpscare is not null)
                {
                    _sfxPlayer.Stream = _jumpscare;
                    _sfxPlayer.PitchScale = 1.0f;
                    _sfxPlayer.Play();
                }
                break;
        }
    }

    private void OnGameWon()
    {
        _climaxLoopPlayer.Stop();
        _ambiencePlayer.Stop();
    }

    private void PlaySurfaceFootstep()
    {
        if (_player is null)
        {
            return;
        }

        AudioStream? chosen = _stepStone;
        PhysicsDirectSpaceState3D? spaceState = GetWorld3D()?.DirectSpaceState;
        if (spaceState is not null)
        {
            Vector3 from = _player.GlobalPosition + new Vector3(0.0f, 0.25f, 0.0f);
            Vector3 to = _player.GlobalPosition + new Vector3(0.0f, -0.60f, 0.0f);
            PhysicsRayQueryParameters3D query = PhysicsRayQueryParameters3D.Create(from, to, collisionMask: 9);
            Godot.Collections.Dictionary hit = spaceState.IntersectRay(query);
            if (hit.TryGetValue("collider", out Variant colliderVar) && colliderVar.AsGodotObject() is Node floorNode)
            {
                if (floorNode.IsInGroup("Surface_Grass"))
                {
                    chosen = _stepGrass ?? chosen;
                }
                else if (floorNode.IsInGroup("Surface_Wood"))
                {
                    chosen = _stepWood ?? chosen;
                }
                else if (floorNode.IsInGroup("Surface_Stone"))
                {
                    chosen = _stepStone ?? chosen;
                }
            }
        }

        if (chosen is not null)
        {
            _footstepPlayer.Stream = chosen;
            _footstepPlayer.PitchScale = (float)GD.RandRange(0.94, 1.06);
            _footstepPlayer.Play();
        }
    }

    private static void StartLooping(AudioStreamPlayer player, AudioStream? stream)
    {
        if (stream is null)
        {
            return;
        }

        if (player.Stream == stream && player.Playing)
        {
            return;
        }

        if (stream is AudioStreamWav wav)
        {
            wav.LoopMode = AudioStreamWav.LoopModeEnum.Forward;
        }

        player.Stream = stream;
        player.Play();
    }

    private T? ResolveNode<T>(NodePath? path, string fallbackName) where T : Node
    {
        if (path is not null && !path.IsEmpty)
        {
            T? explicitNode = GetNodeOrNull<T>(path);
            if (explicitNode is not null)
            {
                return explicitNode;
            }
        }

        return GetTree().CurrentScene?.FindChild(fallbackName, recursive: true, owned: false) as T;
    }
}
