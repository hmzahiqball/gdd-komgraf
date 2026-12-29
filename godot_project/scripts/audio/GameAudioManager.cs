#nullable enable
using Godot;
using LorongSenja.Environment;
using LorongSenja.Player;

namespace LorongSenja.Audio;

/// <summary>
/// Pengelola Resmi Audio Langkah 3 Permukaan, Suara Latar (-22 dB), Detak Kritis, dan SFX (Modul 4)
/// — Bagian Muhammad Rafi Ardiyansyah (251511051).
/// Menggantikan node jembatan sementara AudioBridgeRafi secara otomatis saat aktif.
/// </summary>
public partial class GameAudioManager : Node
{
    public enum SurfaceKind
    {
        Stone,
        Wood,
        Grass,
    }

    [ExportGroup("Pengaturan Volume (dB) — Modul 4")]
    [Export] public float DayAmbienceDb { get; set; } = -28.0f;
    [Export] public float SunsetAmbienceDb { get; set; } = -22.0f;
    [Export] public float FootstepVolumeDb { get; set; } = -9.5f;
    [Export] public float SfxVolumeDb { get; set; } = -5.0f;
    [Export] public float FlickerVolumeDb { get; set; } = -9.5f;
    [Export] public float ClockTickVolumeDb { get; set; } = -8.0f;

    [ExportGroup("Interval Langkah Kaki (Detik)")]
    [Export] public float WalkStepInterval { get; set; } = 0.46f;
    [Export] public float SprintStepInterval { get; set; } = 0.30f;

    private PlayerController? _player;
    private LightingManager? _lightingManager;

    private AudioStreamPlayer _ambiencePlayer = null!;
    private AudioStreamPlayer _footstepPlayer = null!;
    private AudioStreamPlayer _sfxPlayer = null!;
    private AudioStreamPlayer _flickerPlayer = null!;
    private AudioStreamPlayer _clockPlayer = null!;

    private AudioStream? _stepWood;
    private AudioStream? _stepStone;
    private AudioStream? _stepGrass;
    private AudioStream? _ambienceSenja;

    private AudioStream? _sfxDoorOpen;
    private AudioStream? _sfxDoorLocked;
    private AudioStream? _sfxLockerOpen;
    private AudioStream? _sfxPaperNote;
    private AudioStream? _sfxItemPickup;
    private AudioStream? _sfxCardBeep;
    private AudioStream? _sfxClockTick;
    private AudioStream? _sfxLightFlicker;
    private AudioStream? _sfxJumpscare;

    private float _stepTimer;
    private bool _ambienceShouldLoop;
    private bool _flickerShouldLoop;
    private bool _clockShouldLoop;

    public SurfaceKind CurrentSurface { get; private set; } = SurfaceKind.Stone;

    public override void _Ready()
    {
        LoadAudioStreams();
        CreateAudioPlayers();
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

        if (_player.IsPaused || _player.IsClueLetterOpen || _player.HasWon || !_player.IsOnFloor())
        {
            _stepTimer = 0.06f;
            return;
        }

        float horizontalSpeed = new Vector2(_player.Velocity.X, _player.Velocity.Z).Length();
        if (horizontalSpeed < 0.45f)
        {
            _stepTimer = 0.06f;
            return;
        }

        _stepTimer -= (float)delta;
        if (_stepTimer <= 0.0f)
        {
            CurrentSurface = DetectFloorSurface(_player);
            PlayFootstep(CurrentSurface);

            bool isSprinting = horizontalSpeed > (_player.WalkSpeed + 0.8f);
            _stepTimer = isSprinting ? SprintStepInterval : WalkStepInterval;
        }
    }

    private void LoadAudioStreams()
    {
        _stepWood = LoadSafe("res://assets/audio/footsteps/footstep_wood.ogg");
        _stepStone = LoadSafe("res://assets/audio/footsteps/footstep_rock.ogg");
        _stepGrass = LoadSafe("res://assets/audio/footsteps/footstep_grass.ogg");

        _ambienceSenja = LoadSafe("res://assets/audio/ambience/ambience_senja.wav");

        _sfxDoorOpen = LoadSafe("res://assets/audio/sfx/door_open.ogg");
        _sfxDoorLocked = LoadSafe("res://assets/audio/sfx/door_locked.ogg");
        _sfxLockerOpen = LoadSafe("res://assets/audio/sfx/locker_open.ogg");
        _sfxPaperNote = LoadSafe("res://assets/audio/sfx/paper_note.ogg");
        _sfxItemPickup = LoadSafe("res://assets/audio/sfx/item_pickup.ogg");
        _sfxCardBeep = LoadSafe("res://assets/audio/sfx/card_beep.ogg");
        _sfxClockTick = LoadSafe("res://assets/audio/sfx/clock_tick.wav");
        _sfxLightFlicker = LoadSafe("res://assets/audio/sfx/light_flicker.wav")
                           ?? LoadSafe("res://assets/audio/sfx/light_flicer.wav");
        _sfxJumpscare = LoadSafe("res://assets/audio/sfx/jumpscare.wav");
    }

    private static AudioStream? LoadSafe(string resPath)
    {
        return ResourceLoader.Exists(resPath) ? GD.Load<AudioStream>(resPath) : null;
    }

    private void CreateAudioPlayers()
    {
        _ambiencePlayer = new AudioStreamPlayer { Name = "AmbiencePlayer", VolumeDb = SunsetAmbienceDb };
        _footstepPlayer = new AudioStreamPlayer { Name = "FootstepPlayer", VolumeDb = FootstepVolumeDb };
        _sfxPlayer = new AudioStreamPlayer { Name = "SfxPlayer", VolumeDb = SfxVolumeDb };
        _flickerPlayer = new AudioStreamPlayer { Name = "FlickerPlayer", VolumeDb = FlickerVolumeDb };
        _clockPlayer = new AudioStreamPlayer { Name = "ClockTickPlayer", VolumeDb = ClockTickVolumeDb };

        AddChild(_ambiencePlayer);
        AddChild(_footstepPlayer);
        AddChild(_sfxPlayer);
        AddChild(_flickerPlayer);
        AddChild(_clockPlayer);

        _ambiencePlayer.Finished += () => { if (_ambienceShouldLoop) _ambiencePlayer.Play(); };
        _flickerPlayer.Finished += () => { if (_flickerShouldLoop) _flickerPlayer.Play(); };
        _clockPlayer.Finished += () => { if (_clockShouldLoop) _clockPlayer.Play(); };
    }

    private void BindSceneNodes()
    {
        Node? root = GetTree().CurrentScene;
        if (root is null)
        {
            return;
        }

        // Matikan jembatan sementara Putra agar audio tidak berbunyi ganda (dobel)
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

    private static SurfaceKind DetectFloorSurface(PlayerController player)
    {
        Vector3 from = player.GlobalPosition + new Vector3(0.0f, 0.25f, 0.0f);
        Vector3 to = player.GlobalPosition + new Vector3(0.0f, -0.60f, 0.0f);

        var query = PhysicsRayQueryParameters3D.Create(from, to, collisionMask: 9);
        query.Exclude = new Godot.Collections.Array<Rid> { player.GetRid() };

        var result = player.GetWorld3D().DirectSpaceState.IntersectRay(query);
        if (result.Count > 0 && result.TryGetValue("collider", out Variant colliderVar))
        {
            if (colliderVar.AsGodotObject() is Node hitNode)
            {
                if (IsNodeInSurfaceGroup(hitNode, "Surface_Wood"))
                    return SurfaceKind.Wood;
                if (IsNodeInSurfaceGroup(hitNode, "Surface_Grass"))
                    return SurfaceKind.Grass;
                if (IsNodeInSurfaceGroup(hitNode, "Surface_Stone"))
                    return SurfaceKind.Stone;
            }
        }

        return SurfaceKind.Stone;
    }

    private static bool IsNodeInSurfaceGroup(Node node, string groupName)
    {
        Node? current = node;
        while (current is not null)
        {
            if (current.IsInGroup(groupName))
                return true;
            current = current.GetParent();
        }
        return false;
    }

    private void PlayFootstep(SurfaceKind surface)
    {
        AudioStream? stream = surface switch
        {
            SurfaceKind.Wood => _stepWood,
            SurfaceKind.Grass => _stepGrass,
            _ => _stepStone,
        };

        if (stream is null)
        {
            return;
        }

        _footstepPlayer.Stream = stream;
        _footstepPlayer.VolumeDb = FootstepVolumeDb;
        _footstepPlayer.PitchScale = (float)GD.RandRange(0.94, 1.06);
        _footstepPlayer.Play();
    }

    private void OnLightingPhaseChanged(LightingManager.LightingPhase newPhase)
    {
        switch (newPhase)
        {
            case LightingManager.LightingPhase.Day:
                StartAmbience(DayAmbienceDb);
                SetFlickerLoop(false);
                break;

            case LightingManager.LightingPhase.Sunset:
                StartAmbience(SunsetAmbienceDb);
                SetFlickerLoop(false);
                break;

            case LightingManager.LightingPhase.Climax:
                StartAmbience(SunsetAmbienceDb + 2.0f);
                SetFlickerLoop(true);
                break;

            case LightingManager.LightingPhase.Blackout:
                StopAllBackgroundLoops();
                break;
        }
    }

    private void StartAmbience(float volumeDb)
    {
        if (_ambienceSenja is null)
        {
            return;
        }

        _ambienceShouldLoop = true;
        _ambiencePlayer.VolumeDb = volumeDb;
        if (_ambiencePlayer.Stream != _ambienceSenja)
        {
            _ambiencePlayer.Stream = _ambienceSenja;
        }
        if (!_ambiencePlayer.Playing)
        {
            _ambiencePlayer.Play();
        }
    }

    private void SetFlickerLoop(bool active)
    {
        _flickerShouldLoop = active;
        if (active && _sfxLightFlicker is not null)
        {
            _flickerPlayer.Stream = _sfxLightFlicker;
            _flickerPlayer.VolumeDb = FlickerVolumeDb;
            if (!_flickerPlayer.Playing)
            {
                _flickerPlayer.Play();
            }
        }
        else
        {
            _flickerPlayer.Stop();
        }
    }

    public void SetCriticalTimerTicking(bool active)
    {
        _clockShouldLoop = active;
        if (active && _sfxClockTick is not null)
        {
            _clockPlayer.Stream = _sfxClockTick;
            _clockPlayer.VolumeDb = ClockTickVolumeDb;
            if (!_clockPlayer.Playing)
            {
                _clockPlayer.Play();
            }
        }
        else
        {
            _clockPlayer.Stop();
        }
    }

    public void PlayJumpscare()
    {
        StopAllBackgroundLoops();
        if (_sfxJumpscare is not null)
        {
            _sfxPlayer.Stream = _sfxJumpscare;
            _sfxPlayer.VolumeDb = 0.0f;
            _sfxPlayer.PitchScale = 1.0f;
            _sfxPlayer.Play();
        }
    }

    public void StopAllBackgroundLoops()
    {
        _ambienceShouldLoop = false;
        _flickerShouldLoop = false;
        _clockShouldLoop = false;
        _ambiencePlayer.Stop();
        _flickerPlayer.Stop();
        _clockPlayer.Stop();
    }

    public void PlayInteractionSfx(string sfxKey)
    {
        AudioStream? stream = null;
        float pitch = 1.0f;
        float volOffset = 0.0f;

        switch (sfxKey)
        {
            case "door_open":
                stream = _sfxDoorOpen;
                break;
            case "door_locked":
            case "card_denied":
                stream = _sfxDoorLocked;
                break;
            case "card_granted":
                stream = _sfxCardBeep;
                break;
            case "computer_use":
                stream = _sfxCardBeep;
                pitch = 1.15f;
                break;
            case "locker_open":
                stream = _sfxLockerOpen;
                break;
            case "locker_close":
                stream = _sfxLockerOpen;
                pitch = 0.85f;
                break;
            case "paper_letter":
                stream = _sfxPaperNote;
                break;
            case "item_pickup":
                stream = _sfxItemPickup;
                break;
            case "lamp_toggle":
                stream = _sfxCardBeep;
                pitch = 1.35f;
                volOffset = -4.0f;
                break;
        }

        if (stream is null)
        {
            return;
        }

        _sfxPlayer.Stream = stream;
        _sfxPlayer.VolumeDb = SfxVolumeDb + volOffset;
        _sfxPlayer.PitchScale = pitch;
        _sfxPlayer.Play();
    }

    private void OnPauseToggled(bool isPaused)
    {
        _ambiencePlayer.StreamPaused = isPaused;
        _flickerPlayer.StreamPaused = isPaused;
        _clockPlayer.StreamPaused = isPaused;
    }
}