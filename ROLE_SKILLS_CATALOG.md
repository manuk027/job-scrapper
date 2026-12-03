# Game Development Role-Based Skills Catalog

**Document Reference:** GDEV-SKILLS-ROLE-2026  
**Description:** Dedicated reference catalog mapping technical competencies, tooling, demand frequency, recommended portfolio projects, and learning resources across specialized Game Development job roles.

---

## Table of Roles Covered
1. [Game Developer (Core / Generalist)](#1-game-developer-core--generalist)
2. [Unreal Engine Developer / Gameplay Engineer](#2-unreal-engine-developer--gameplay-engineer)
3. [Unity Developer / Mobile Game Programmer](#3-unity-developer--mobile-game-programmer)
4. [Graphics & Rendering Programmer (AAA)](#4-graphics--rendering-programmer-aaa)
5. [Multiplayer Netcode & Systems Engineer](#5-multiplayer-netcode--systems-engineer)
6. [2D & Web Canvas Game Developer](#6-2d--web-canvas-game-developer)
7. [Game AI Programmer](#7-game-ai-programmer)
8. [Game Designer & Systems Architect](#8-game-designer--systems-architect)
9. [Game Producer & Technical Project Manager](#9-game-producer--technical-project-manager)

---

## 1. Game Developer (Core / Generalist)
*Focus: Foundational systems, core languages, math, game loops, and cross-discipline programming.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Beginner** | C# & Object-Oriented Programming | Language | Core / Must-Have | 85% | C#, Visual Studio, OOP, Polymorphism | Text-based turn-based RPG or 2D maze solver | [GeeksforGeeks C#](https://www.geeksforgeeks.org/c-sharp-programming-language/) |
| **Beginner** | C++ Fundamentals & Memory Management | Language | Core / Must-Have | 80% | C++, Pointers, References, STL (vector, map) | Command-line battle simulator with dynamic inventory | [GeeksforGeeks C++](https://www.geeksforgeeks.org/c-plus-plus/) |
| **Beginner** | Linear Algebra & Vector Mathematics | Mathematics | Core / Must-Have | 75% | Vectors, Dot/Cross Product, Coordinate Spaces | Ballistic trajectory calculator with gravity | [Vector Math for Games](https://www.geeksforgeeks.org/vector-mathematics-game-development/) |
| **Intermediate** | Game Loop Architecture & State Machines | Architecture | Core / Must-Have | 70% | FSM, Delta Time, Update/FixedUpdate | Complete 2D platformer with variable jump and coyote time | [Game Programming Patterns](https://gameprogrammingpatterns.com/state.html) |
| **Intermediate** | Memory Management & Object Pooling | Optimization | Core / Must-Have | 65% | Object Pools, Generics, GC Spike Prevention | Bullet-hell shooter spawning 10,000 active bullets at 60 FPS | [Unity Object Pooling](https://learn.unity.com/tutorial/introduction-to-object-pooling) |
| **Experienced** | Cross-Platform Profiling & Bottleneck Resolution | Optimization | Advanced | 60% | RenderDoc, CPU/GPU Profiling, Draw Calls | Performance audit reducing frame time from 45ms to 16.6ms | [RenderDoc](https://renderdoc.org/) |

---

## 2. Unreal Engine Developer / Gameplay Engineer
*Focus: Unreal Engine 5, C++ actor classes, Blueprints, GAS, Chaos physics, and Lumen.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Beginner** | Unreal Engine 5 Core & Actor Lifecycle | Game Engine | Core / Must-Have | 88% | UE5 Editor, Actor Lifecycle, Components, GameMode | Interactive room with door triggers and camera transitions | [Epic Developer Learning](https://dev.epicgames.com/community/learning) |
| **Intermediate** | Unreal C++ & Blueprint Architecture Interop | Game Engine | Core / Must-Have | 90% | UCLASS, UPROPERTY, UFUNCTION, BlueprintNativeEvent | 3D character controller with ledge-climbing and sliding | [Unreal C++ Documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cpp-in-unreal-engine) |
| **Intermediate** | Animation Blueprints, Blendspaces & Control Rig | Animation | Important | 70% | Anim Blueprints, State Machines, IK Foot Placement | Third-person combat animation system with combo branching | [Unreal Animation Docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprints-in-unreal-engine) |
| **Experienced** | Gameplay Ability System (GAS) | Architecture | Advanced | 65% | GAS Framework, Gameplay Effects, Attribute Sets | Multi-hero ability system with cooldowns and status buffs | [GAS Documentation](https://github.com/tranek/GASDocumentation) |
| **Experienced** | Lumen Lighting, Nanite & Chaos Physics | Graphics & Phys | Advanced | 60% | Lumen Global Illumination, Chaos Solver, Nanite | High-fidelity demo with destructible environments | [Lumen Documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine) |

---

## 3. Unity Developer / Mobile Game Programmer
*Focus: Unity C#, ScriptableObjects, URP/Shader Graph, mobile optimization, and DOTS.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Beginner** | Unity Architecture, Prefabs & Component Scripting | Game Engine | Core / Must-Have | 85% | Unity Editor, Prefabs, Transforms, Event Systems | Endless 2D runner with dynamic obstacle spawning and UI | [Unity Learn Hub](https://learn.unity.com/) |
| **Intermediate** | ScriptableObjects & Modular Architecture | Architecture | Core / Must-Have | 78% | ScriptableObjects, Game Events, Decoupled Systems | Modular inventory and item trading system | [ScriptableObject Architecture](https://unity.com/how-to/architect-game-code-scriptable-objects) |
| **Intermediate** | Universal Render Pipeline (URP) & Shader Graph | Rendering | Important | 70% | URP, Shader Graph, Custom Nodes, Post-Processing | Stylized toon water shader with depth foam and refraction | [Unity Shader Graph](https://learn.unity.com/tutorial/shader-graph) |
| **Experienced** | Data-Oriented Technology Stack (DOTS / ECS) | Performance | Advanced | 55% | Unity Entities, C# Job System, Burst Compiler | Autonomous flocking simulation running 100,000 fish at 60 FPS | [Unity DOTS](https://unity.com/dots) |
| **Experienced** | Mobile Asset Packaging (Addressables) & Memory Budgeting | Mobile Opt | Core / Must-Have | 75% | Addressables, Cloud Delivery, ASTC Compression | Dynamic DLC level-loading pipeline downloading content on demand | [Unity Addressables](https://docs.unity3d.com/Packages/com.unity.addressables@latest) |

---

## 4. Graphics & Rendering Programmer (AAA)
*Focus: Low-level graphics APIs (Vulkan, DirectX 12), HLSL compute shaders, clustered rendering, and ray tracing.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Intermediate** | Modern HLSL/GLSL Shader Programming & PBR | Shaders | Core / Must-Have | 85% | HLSL, GLSL, Cook-Torrance Specular BRDF, PBR | Physically-based shader with roughness and metallic maps | [Learn OpenGL PBR](https://learnopengl.com/PBR/Theory) |
| **Experienced** | Low-Level Graphics APIs (DirectX 12 / Vulkan) | Graphics APIs | Core / Must-Have | 88% | DirectX 12, Vulkan, Command Queues, PSO, Descriptor Sets | Custom C++ Forward+ clustered renderer from scratch | [Vulkan Tutorial](https://vulkan-tutorial.com/) |
| **Experienced** | Compute Shaders & GPU-Driven Rendering | Computing | Advanced | 70% | Compute Kernels, GPU Frustum Culling, StructuredBuffers | GPU-accelerated water fluid simulation | [HLSL Compute Shaders](https://www.geeksforgeeks.org/introduction-to-hlsl-high-level-shading-language/) |
| **Experienced** | Hardware Ray Tracing (DXR / Vulkan RT) | Advanced RT | Advanced | 55% | DXR, BLAS/TLAS Acceleration Structures, Ray Gen | Real-time hybrid ray-traced reflections pass | [NVIDIA Ray Tracing](https://developer.nvidia.com/rtx/ray-tracing) |

---

## 5. Multiplayer Netcode & Systems Engineer
*Focus: Sockets, authoritative server design, client-side prediction, lag compensation, and packet serialization.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Intermediate** | Socket Programming & Reliable UDP Protocols | Networking | Core / Must-Have | 80% | C++ Sockets, UDP, TCP, Bitpacking, Packet Loss Sim | Custom reliable UDP networking library with simulated packet drop | [Gaffer On Games](https://gafferongames.com/post/sending_and_receiving_packets/) |
| **Experienced** | Client-Side Prediction & Server Reconciliation | Architecture | Core / Must-Have | 88% | Deterministic Physics, Input Buffers, Auth Servers | Multiplayer arena shooter with 150ms simulated ping | [Client-Server Netcode](https://gafferongames.com/post/client_server_connection/) |
| **Experienced** | Lag Compensation & Hit Registration Rewind | Architecture | Core / Must-Have | 75% | Server-Side Hitbox History, Time Rewind, Anti-Cheat | Lag-compensated projectile and hitscan combat system | [Valve Multiplayer Networking](https://developer.valvesoftware.com/wiki/Source_Multiplayer_Networking) |

---

## 6. 2D & Web Canvas Game Developer
*Focus: HTML5 Canvas, WebGL, Phaser 3, Pixi.js, Kaboom.js, and mobile web gaming.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Beginner** | JavaScript (ES6+) / TypeScript Fundamentals | Web Code | Core / Must-Have | 90% | JS, TypeScript, Promises, Canvas 2D API | Retro Arcade Breakout on HTML5 Canvas | [JavaScript Guide](https://www.geeksforgeeks.org/javascript-tutorial/) |
| **Intermediate** | Phaser 3 Game Framework | Web Engine | Core / Must-Have | 82% | Phaser 3, Arcade Physics, Tilemaps, Spritesheets | 2D top-down dungeon crawler with inventory | [Phaser Learning](https://phaser.io/learn) |
| **Intermediate** | Pixi.js & WebGL 2D Rendering Engine | Web Graphics | Important | 75% | Pixi.js, WebGL, Particle Containers, Spine 2D | Card battle game with 60 FPS WebGL animations | [Pixi.js Tutorials](https://pixijs.com/tutorials) |
| **Intermediate** | Kaboom.js Lightweight Prototyping | Prototyping | Important | 55% | Kaboom.js, Component System, Sprite Animations | Multi-level platformer built in under 4 hours | [Kaboom.js Hub](https://kaboomjs.com/) |

---

## 7. Game AI Programmer
*Focus: Pathfinding, navigation meshes, Behavior Trees, GOAP, and environmental query systems.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Beginner** | A* Pathfinding & Grid Graph Search | Algorithms | Core / Must-Have | 85% | A* Algorithm, Dijkstra, Breadth-First Search, Manhattan | Interactive grid pathfinder with dynamic obstacles | [A* Search Guide](https://www.geeksforgeeks.org/a-search-algorithm/) |
| **Intermediate** | Behavior Trees & Blackboard Architecture | AI Systems | Core / Must-Have | 88% | Behavior Trees, Selector/Sequence Nodes, Blackboards | Stealth enemy squad with patrol, alert, and search states | [Behavior Trees Guide](https://www.gamedeveloper.com/programming/behavior-trees-for-ai-how-they-work) |
| **Experienced** | Goal-Oriented Action Planning (GOAP) & Utility AI | Advanced AI | Advanced | 60% | GOAP Planners, World State Atoms, Utility Scoring | Autonomous NPC simulation satisfying needs dynamically | [GOAP Architecture](https://alumni.media.mit.edu/~jorkin/goap.html) |

---

## 8. Game Designer & Systems Architect
*Focus: Mechanics prototyping, progression systems, economy balancing, level pacing, and telemetry.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Beginner** | Game Mechanics Design & Greyboxing | Design | Core / Must-Have | 85% | Paper Prototyping, Greybox Geometry, Level Flow | Playable greybox obstacle course with pacing beats | [Game Developer Design](https://www.gamedeveloper.com/design) |
| **Intermediate** | Game Economy & Progression System Balancing | Economy | Core / Must-Have | 80% | Mathematical Modeling, Drop Tables, Sink/Faucets | Progression economy spreadsheet balancing 50 weapon tiers | [Machinations](https://machinations.io/) |
| **Experienced** | Telemetry, LiveOps & Analytics Tuning | Analytics | Important | 70% | Funnel Analysis, D1/D7/D30 Retention, Heatmaps | Player telemetry integration tracking churn curves | [GameAnalytics Blog](https://gameanalytics.com/blog/) |

---

## 9. Game Producer & Technical Project Manager
*Focus: Agile/Scrum, milestone gates, cross-discipline coordination, and console certification.*

| Level | Skill Name | Category | Importance | Market Demand | Key Tools & Concepts | Recommended Portfolio Project | Learning Resource |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Beginner** | Agile & Scrum for Game Development | Management | Core / Must-Have | 90% | Jira, Confluence, Sprint Backlogs, Burndown | Sprint roadmap and backlog for 6-month indie game cycle | [Atlassian Agile](https://www.atlassian.com/agile) |
| **Intermediate** | Milestone Gates & Cross-Discipline Coordination | Production | Core / Must-Have | 85% | Vertical Slice, Alpha/Beta Gates, Risk Matrices | Risk management audit across code, art, and QA teams | [Game Production Guide](https://www.gamedeveloper.com/production) |
| **Experienced** | Platform Certification & Publishing (TRC/TCR/ESRB) | Publishing | Advanced | 75% | Sony TRC, Microsoft TCR, Nintendo Specs, ESRB/PEGI | Full certification compliance checklist for console release | [Epic Console Deployment](https://dev.epicgames.com/) |

---
*Catalog maintained in sync with `skills_by_role.csv` and `skills_by_role.json`.*

