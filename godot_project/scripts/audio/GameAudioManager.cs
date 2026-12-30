#nullable enable
using Godot;
using LorongSenja.Environment;
using LorongSenja.Player;

namespace LorongSenja.Audio;

/// <summary>
/// Pengelola Audio Modul 4 berbasis Node AudioStreamPlayer — Muhammad Rafi Ardiyansyah (251511051).
/// </summary>
public partial class GameAudioManager : Node
{
    [ExportGroup("Pengaturan Langkah & Batas Pintu Lobi")]
    [Export] public float LobbyDoorThresholdZ { get; set; } = 11.3f;
    [Export] public float WalkStepInterval { get; set; } = 0.46f;
    [Export] public float SprintStepInterval { get; set; } = 0.30f;

    [ExportGroup("Sampel Langkah 3 Permukaan (Drag & Drop .ogg)")]
    [Export] public AudioStream? StepWood { get; set; }
    [Export] public AudioStream? StepStone { get; set; }
    [Export] public AudioStream? StepGrass { get; set; }

    [ExportGroup("Sampel SFX Interaksi & Horor (Drag & Drop)")]
    [Export] public AudioStream? SfxDoorOpen { get; set; }
    [Export] public AudioStream? SfxDoorLocked { get; set; }
    [Export] public AudioStream? SfxLockerOpen { get; set; }
    [Export] public AudioStream? SfxPaperNote { get; set; }
    [Export] public AudioStream? SfxItemPickup { get; set; }
    [Export] public AudioStream? SfxCardBeep { get; set; }
    [Export] public AudioStream? SfxJumpscare { get; set; }

    private const float SilentDb = -55.0f;

    private AudioStreamPlayer _ambiencePlayer = null!;
    private AudioStreamPlayer _footstepPlayer = null!;
    private AudioStreamPlayer _sfxPlayer = null!;
    private AudioStreamPlayer _flickerPlayer = null!;
    private AudioStreamPlayer _clockPlayer = null!;

    private PlayerController? _player;
    private LightingManager? _lightingManager;

    private float _outdoorTargetDb;
    private float _baseSfxDb;
    private float _stepTimer;
    private bool _ambienceLoop;
    private bool _flickerLoop;
    private bool _clockLoop;
    private bool _isBlackout;

    public override void _Ready()
    {
        // 1. Ambil 5 node AudioStreamPlayer dari Panel Scene
        _ambiencePlayer = GetNode<AudioStreamPlayer>("AmbiencePlayer");
        _footstepPlayer = GetNode<AudioStreamPlayer>("FootstepPlayer");
        _sfxPlayer = GetNode<AudioStreamPlayer>("SfxPlayer");
        _flickerPlayer = GetNode<AudioStreamPlayer>("FlickerPlayer");
        _clockPlayer = GetNode<AudioStreamPlayer>("ClockTickPlayer");

        _outdoorTargetDb = _ambiencePlayer.VolumeDb;
        _baseSfxDb = _sfxPlayer.VolumeDb;

        // Cadangan otomatis jika ada slot Inspector yang belum sempat di-drag
        FillFallbackStreamsIfEmpty();

        // Loop otomatis untuk suara latar, lampu kedip, dan detak jam
        _ambiencePlayer.Finished += () => { if (_ambienceLoop) _ambiencePlayer.Play(); };
        _flickerPlayer.Finished += () => { if (_flickerLoop) _flickerPlayer.Play(); };
        _clockPlayer.Finished += () => { if (_clockLoop) _clockPlayer.Play(); };

        CallDeferred(MethodName.BindSceneNodes);
    }

    public override void _ExitTree()
    {
        if (_lightingManager is not null)
        {
            _lightingManager.PhaseChanged -= OnLightingPhaseChanged;
        }

        if (_player is not null)
        {
            _player.InteractionAudioRequested -= PlayInteractionSfx;
            _player.GameWon -= StopAllBackgroundLoops;
            _player.PauseToggled -= OnPauseToggled;
        }
    }

    public override void _PhysicsProcess(double delta)
    {
        if (_player is null || !IsInstanceValid(_player))
        {
            return;
        }

        float dt = (float)delta;
        UpdateOutdoorAmbience(dt);

        if (_player.IsPaused || _player.IsClueLetterOpen || _player.HasWon || !_player.IsOnFloor())
        {
            _stepTimer = 0.06f;
            return;
        }

        float speed = new Vector2(_player.Velocity.X, _player.Velocity.Z).Length();
        if (speed < 0.45f)
        {
            _stepTimer = 0.06f;
            return;
        }

        _stepTimer -= dt;
        if (_stepTimer <= 0.0f)
        {
            PlayFootstepForCurrentFloor(_player);
            bool isSprinting = speed > (_player.WalkSpeed + 0.8f);
            _stepTimer = isSprinting ? SprintStepInterval : WalkStepInterval;
        }
    }

    private void UpdateOutdoorAmbience(float dt)
    {
        if (_player is null || _ambiencePlayer.Stream is null || _isBlackout || _player.HasWon)
        {
            return;
        }

        bool isOutside = _player.GlobalPosition.Z > LobbyDoorThresholdZ && !_player.HasCompletedLabTask;
        if (isOutside)
        {
            _ambienceLoop = true;
            if (!_ambiencePlayer.Playing)
            {
                _ambiencePlayer.VolumeDb = _outdoorTargetDb;
                _ambiencePlayer.Play();
            }
            else
            {
                _ambiencePlayer.VolumeDb = Mathf.MoveToward(_ambiencePlayer.VolumeDb, _outdoorTargetDb, 40.0f * dt);
            }
        }
        else if (_ambiencePlayer.Playing)
        {
            _ambiencePlayer.VolumeDb = Mathf.MoveToward(_ambiencePlayer.VolumeDb, SilentDb, 45.0f * dt);
            if (_ambiencePlayer.VolumeDb <= SilentDb + 0.5f)
            {
                _ambienceLoop = false;
                _ambiencePlayer.Stop();
            }
        }
    }

    private void PlayFootstepForCurrentFloor(PlayerController player)
    {
        AudioStream? chosenStream = StepStone;

        Vector3 from = player.GlobalPosition + new Vector3(0.0f, 0.25f, 0.0f);
        Vector3 to = player.GlobalPosition + new Vector3(0.0f, -0.60f, 0.0f);
        var query = PhysicsRayQueryParameters3D.Create(from, to, collisionMask: 9);
        query.Exclude = new Godot.Collections.Array<Rid> { player.GetRid() };

        var hit = player.GetWorld3D().DirectSpaceState.IntersectRay(query);
        if (hit.Count > 0 && hit.TryGetValue("collider", out Variant col) && col.AsGodotObject() is Node floorNode)
        {
            if (IsInSurfaceGroup(floorNode, "Surface_Wood"))
                chosenStream = StepWood;
            else if (IsInSurfaceGroup(floorNode, "Surface_Grass"))
                chosenStream = StepGrass;
            else if (IsInSurfaceGroup(floorNode, "Surface_Stone"))
                chosenStream = StepStone;
        }

        if (chosenStream is not null)
        {
            _footstepPlayer.Stream = chosenStream;
            _footstepPlayer.PitchScale = (float)GD.RandRange(0.94, 1.06);
            _footstepPlayer.Play();
        }
    }

    private static bool IsInSurfaceGroup(Node node, string groupName)
    {
        Node? curr = node;
        while (curr is not null)
        {
            if (curr.IsInGroup(groupName))
                return true;
            curr = curr.GetParent();
        }
        return false;
    }

    private void BindSceneNodes()
    {
        Node? root = GetTree().CurrentScene;
        if (root is null)
        {
            return;
        }

        // Hapus jembatan sementara Putra agar suara tidak dobel
        Node? tempBridge = root.FindChild("AudioBridgeRafi", recursive: true, owned: false);
        if (tempBridge is not null)
        {
            tempBridge.SetPhysicsProcess(false);
            tempBridge.QueueFree();
        }

        _player = root.FindChild("Player", recursive: true, owned: false) as PlayerController;
        _lightingManager = root.FindChild("LightingManager", recursive: true, owned: false) as LightingManager;

        if (_player is not null)
        {
            _player.InteractionAudioRequested += PlayInteractionSfx;
            _player.GameWon += StopAllBackgroundLoops;
            _player.PauseToggled += OnPauseToggled;
        }

        if (_lightingManager is not null)
        {
            _lightingManager.PhaseChanged += OnLightingPhaseChanged;
            OnLightingPhaseChanged(_lightingManager.CurrentPhase);
        }
    }

    private void OnLightingPhaseChanged(LightingManager.LightingPhase newPhase)
    {
        switch (newPhase)
        {
            case LightingManager.LightingPhase.Day:
            case LightingManager.LightingPhase.Sunset:
                _isBlackout = false;
                _flickerLoop = false;
                _flickerPlayer.Stop();
                break;

            case LightingManager.LightingPhase.Climax:
                _isBlackout = false;
                _flickerLoop = true;
                if (_flickerPlayer.Stream is not null && !_flickerPlayer.Playing)
                    _flickerPlayer.Play();
                break;

            case LightingManager.LightingPhase.Blackout:
                _isBlackout = true;
                StopAllBackgroundLoops();
                break;
        }
    }

    public void SetCriticalTimerTicking(bool active)
    {
        _clockLoop = active;
        if (active && _clockPlayer.Stream is not null)
        {
            if (!_clockPlayer.Playing)
                _clockPlayer.Play();
        }
        else
        {
            _clockPlayer.Stop();
        }
    }

    public void PlayJumpscare()
    {
        _isBlackout = true;
        StopAllBackgroundLoops();
        if (SfxJumpscare is not null)
        {
            _sfxPlayer.Stream = SfxJumpscare;
            _sfxPlayer.VolumeDb = 0.0f;
            _sfxPlayer.PitchScale = 1.0f;
            _sfxPlayer.Play();
        }
    }

    public void StopAllBackgroundLoops()
    {
        _ambienceLoop = false;
        _flickerLoop = false;
        _clockLoop = false;
        _ambiencePlayer.Stop();
        _flickerPlayer.Stop();
        _clockPlayer.Stop();
    }

    public void PlayInteractionSfx(string sfxKey)
    {
        (AudioStream? stream, float pitch) = sfxKey switch
        {
            "door_open" => (SfxDoorOpen, 1.0f),
            "door_locked" or "card_denied" => (SfxDoorLocked, 1.0f),
            "card_granted" => (SfxCardBeep, 1.0f),
            "computer_use" => (SfxCardBeep, 1.15f),
            "locker_open" => (SfxLockerOpen, 1.0f),
            "locker_close" => (SfxLockerOpen, 0.85f),
            "paper_letter" => (SfxPaperNote, 1.0f),
            "item_pickup" => (SfxItemPickup, 1.0f),
            "lamp_toggle" => (SfxCardBeep, 1.35f),
            _ => (null, 1.0f),
        };

        if (stream is null)
        {
            return;
        }

        _sfxPlayer.Stream = stream;
        _sfxPlayer.VolumeDb = _baseSfxDb;
        _sfxPlayer.PitchScale = pitch;
        _sfxPlayer.Play();
    }

    private void OnPauseToggled(bool isPaused)
    {
        _ambiencePlayer.StreamPaused = isPaused;
        _flickerPlayer.StreamPaused = isPaused;
        _clockPlayer.StreamPaused = isPaused;
    }

    private void FillFallbackStreamsIfEmpty()
    {
        StepWood ??= LoadSafe("res://assets/audio/footsteps/footstep_wood.ogg");
        StepStone ??= LoadSafe("res://assets/audio/footsteps/footstep_rock.ogg");
        StepGrass ??= LoadSafe("res://assets/audio/footsteps/footstep_grass.ogg");
        SfxDoorOpen ??= LoadSafe("res://assets/audio/sfx/door_open.ogg");
        SfxDoorLocked ??= LoadSafe("res://assets/audio/sfx/door_locked.ogg");
        SfxLockerOpen ??= LoadSafe("res://assets/audio/sfx/locker_open.ogg");
        SfxPaperNote ??= LoadSafe("res://assets/audio/sfx/paper_note.ogg");
        SfxItemPickup ??= LoadSafe("res://assets/audio/sfx/item_pickup.ogg");
        SfxCardBeep ??= LoadSafe("res://assets/audio/sfx/card_beep.ogg");
        SfxJumpscare ??= LoadSafe("res://assets/audio/sfx/jumpscare.wav");
        _ambiencePlayer.Stream ??= LoadSafe("res://assets/audio/ambience/ambience_senja.wav");
        _flickerPlayer.Stream ??= LoadSafe("res://assets/audio/sfx/light_flicker.wav")
                                  ?? LoadSafe("res://assets/audio/sfx/light_flicer.wav");
        _clockPlayer.Stream ??= LoadSafe("res://assets/audio/sfx/clock_tick.wav");
    }

    private static AudioStream? LoadSafe(string path) =>
        ResourceLoader.Exists(path) ? GD.Load<AudioStream>(path) : null;
}