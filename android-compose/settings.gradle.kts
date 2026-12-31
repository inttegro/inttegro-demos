pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        maven {
            url = rootDir.resolve("../.inttegro/android/0.5.1/inttegro-maven").toURI()
            content { includeGroup("com.inttegro") }
        }
        google()
        mavenCentral()
    }
}

rootProject.name = "InttegroComposeDemo"
include(":app")
