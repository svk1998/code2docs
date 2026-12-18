# Stack hints

Where common stacks keep entry points, configuration, data models and run commands. Use
this when the scan misses something for a framework, or to know where to look first.

## Contents

- [Python: FastAPI, Flask, Django, Celery](#python)
- [Java and Kotlin: Spring Boot](#java-and-kotlin-spring-boot)
- [Android](#android)
- [Node and TypeScript: Express, NestJS, Next.js](#node-and-typescript)
- [Frontends: React, Vue, Angular](#frontends)
- [Go](#go)
- [Rust](#rust)
- [C and C++](#c-and-c)
- [.NET](#net)
- [Infrastructure and deployment](#infrastructure-and-deployment)

## Python

| What | Where to look |
|---|---|
| Entry (FastAPI) | `FastAPI()` app, `APIRouter(prefix=…)`, `@router.get/post…`, `include_router`; startup in `lifespan` or `@app.on_event` |
| Entry (Flask) | `Flask(__name__)`, `Blueprint(url_prefix=…)`, `@bp.route(…, methods=[…])` |
| Entry (Django) | `urls.py` `path()/re_path()` → views; `management/commands/*.py`; `apps.py` |
| Jobs | Celery `@shared_task` / `@app.task`, `beat_schedule`; APScheduler `add_job`; cron in Dockerfile/k8s |
| Config | `os.environ`/`os.getenv`, pydantic `BaseSettings`, Django `settings.py`, `.env` + `python-dotenv` |
| Data | SQLAlchemy models (`declarative_base`, `Mapped[...]`), Alembic `versions/`, Django `models.py` + `migrations/`, Pydantic schemas for API shapes |
| Run / test | `pyproject.toml` scripts, `Makefile`, `uvicorn module:app`, `manage.py runserver`, `pytest`, `tox` |

Pydantic request/response models double as the API contract; document their fields in `api.md`.

## Java and Kotlin: Spring Boot

| What | Where to look |
|---|---|
| Entry | `@SpringBootApplication` main; `@RestController`/`@Controller` + `@RequestMapping` prefix on the class + `@GetMapping`… on methods |
| Jobs / events | `@Scheduled`, `@KafkaListener`, `@RabbitListener`, `@EventListener`, `CommandLineRunner` |
| Config | `application.yml`/`application-<profile>.yml`/`.properties`, `@Value("${…}")`, `@ConfigurationProperties` classes; env vars override as `SPRING_DATASOURCE_URL` style |
| Data | `@Entity` classes, `JpaRepository` interfaces, Flyway `db/migration/V*__*.sql`, Liquibase changelogs |
| Wiring | `@Configuration` + `@Bean`, constructor injection; `@Service`, `@Component` |
| Run / test | `./mvnw spring-boot:run`, `./gradlew bootRun`, `./mvnw test`, profiles via `SPRING_PROFILES_ACTIVE` |

Full route = class-level `@RequestMapping` + method mapping; the scan reports them separately.

## Android

| What | Where to look |
|---|---|
| Entry | `AndroidManifest.xml` (activities, services, receivers, intent filters, permissions); `Application` subclass; navigation graph `res/navigation/*.xml` or Compose `NavHost` |
| Screens | `Activity`/`Fragment` classes, `@Composable` screens, ViewModels |
| Data | Room `@Entity`/`@Dao`/`@Database`, Retrofit interfaces (the backend API), DataStore/SharedPreferences |
| Config | `build.gradle(.kts)` `buildConfigField`, `productFlavors`, `local.properties`, `gradle.properties` |
| Background | `WorkManager` workers, `Service`, `BroadcastReceiver`, FCM `FirebaseMessagingService` |
| Run / test | `./gradlew assembleDebug`, `./gradlew test`, `connectedAndroidTest` |

Features are user flows; trace screen → ViewModel → repository → API/DB.

## Node and TypeScript

| What | Where to look |
|---|---|
| Entry (Express) | `express()`, `app.use('/prefix', router)`, `router.get/post…`; server start in `index`/`server`/`app` file |
| Entry (NestJS) | `@Module`, `@Controller('prefix')` + `@Get()`…; `main.ts` `NestFactory.create`; `@MessagePattern`, `@Cron` |
| Entry (Next.js) | `app/**/page.tsx`, `app/**/route.ts`, `pages/api/**`, server actions (`'use server'`), `middleware.ts` |
| Config | `process.env.X`, `.env*`, `config/` modules, `@nestjs/config` |
| Data | Prisma `schema.prisma` + `migrations/`, TypeORM `@Entity`, Sequelize/Mongoose models, Knex migrations |
| Run / test | `package.json` `scripts` (dev/start/build/test), workspaces in `pnpm-workspace.yaml`/`turbo.json` |

Full route = mount prefix in `app.use()` + the router path; check where each router is mounted.

## Frontends

| What | Where to look |
|---|---|
| Entry | `main.tsx`/`index.tsx` (`createRoot`), `App.tsx`, router config (`createBrowserRouter`, `<Routes>`, `vue-router`, Angular `Routes`) |
| State and data | Redux/Zustand/Pinia stores, React Query hooks, API client modules (`api.ts`, `services/`) |
| Config | `import.meta.env.VITE_*`, `process.env.NEXT_PUBLIC_*`, `environment.ts` (Angular) |
| Run / test | `npm run dev/build/test`, Storybook |

Document user flows and which backend endpoints each flow calls.

## Go

| What | Where to look |
|---|---|
| Entry | `cmd/<name>/main.go` (one binary each), `func main()`; `http.HandleFunc`, `mux.HandleFunc`, gin/echo/chi `r.GET(…)`; cobra commands in `cmd/` |
| Packages | `internal/` (private), `pkg/` (shared); files in one directory form one package |
| Config | `os.Getenv`, `flag`, viper, `envconfig` struct tags |
| Data | `migrations/*.sql` (golang-migrate, goose), sqlc `query.sql` + generated code, GORM models |
| Run / test | `go run ./cmd/<name>`, `go test ./...`, `Makefile` |

## Rust

| What | Where to look |
|---|---|
| Entry | `src/main.rs`, `src/bin/*.rs`, `[[bin]]` in `Cargo.toml`; axum/actix `Router::new().route(…)`; clap `#[derive(Parser)]` |
| Structure | `lib.rs` re-exports = public API; workspace members in root `Cargo.toml` |
| Config | `std::env::var`, `config` crate, clap `env = "…"` |
| Data | sqlx `migrations/`, diesel `schema.rs` + `migrations/` |
| Run / test | `cargo run --bin <name>`, `cargo test`, feature flags in `Cargo.toml` |

## C and C++

| What | Where to look |
|---|---|
| Entry | `int main(` per executable; `add_executable` targets in `CMakeLists.txt`; for libraries, public headers in `include/` are the API |
| Build | `CMakeLists.txt` options (`option(…)`), presets `CMakePresets.json`, Conan/vcpkg manifests, Bazel `BUILD` |
| Config | compile-time `#define`/CMake options, config files parsed at startup, `getenv` |
| Run / test | `cmake -S . -B build && cmake --build build`, `ctest --test-dir build` |

Document build options and supported platforms in getting-started; the public header API in `api.md`.

## .NET

| What | Where to look |
|---|---|
| Entry | `Program.cs` (minimal APIs `app.MapGet(…)`), `[ApiController]` + `[Route]` + `[HttpGet]`, `BackgroundService` / `IHostedService` |
| Config | `appsettings.json`, `appsettings.<Env>.json`, `IOptions<T>` classes, env vars with `__` separators |
| Data | EF Core `DbContext`, `Migrations/` folder, entity classes |
| Run / test | `dotnet run --project …`, `dotnet test` |

## Infrastructure and deployment

Read these for getting-started and the architecture "Deployment" section; don't document
them line by line:

- `Dockerfile` (base image, exposed port, start command), `docker-compose.yml` (services
  the app needs locally: DB, cache, broker)
- `.github/workflows/*`, `Jenkinsfile`, `.gitlab-ci.yml` (what CI checks, how it deploys)
- `k8s/`, `helm/`, `charts/`, `*.tf` (runtime env vars, replicas, schedules, secrets names)
