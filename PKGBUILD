# Maintainer: wyf9661 <wyf9661@hotmail.com>
# Contributor: Nous Research <ops@nousresearch.com>

_pkgname=hermes-agent
pkgname=python-${_pkgname}
tag=1.0.0
pkgver=1.0.0
pkgrel=1
_commit=2e0157dd930767521e3f9ed1a7f61a7b59a0576d
pkgdesc="The self-improving AI agent — creates skills from experience, improves them during use, and runs anywhere"
arch=('any')
url="https://github.com/NousResearch/${_pkgname}"
license=('MIT')
depends=('nodejs>=26' 'python>=3.14' 'python-dotenv' 'python-prompt_toolkit' 'python-openai' 'python-fire'
          'python-ruamel-yaml' 'python-rich' 'python-pyjwt' 'python-tenacity' 'python-yaml'
          'python-httpx' 'python-socksio' 'python-requests' 'python-jinja' 'python-pydantic' 'python-psutil'
          'python-markdown' 'python-pathspec' 'python-ptyprocess' 'python-snowballstemmer'
          'python-certifi' 'python-truststore' 'python-tomli-w' 'python-packaging' 'python-urllib3' 'python-websockets'
          'python-pillow' 'python-pillow-heif' 'python-multipart' 'python-cryptography'
          'python-fastapi' 'python-starlette' 'python-croniter' 'uvicorn'
          'python-httptools' 'python-watchfiles' 'python-nemo-relay>=0.11' 'python-nemo-relay<0.12')
optdepends=('python-telegram-bot: Telegram messaging support'
            'python-discord: Discord messaging support (PyPI: discord.py)'
            'python-aiohttp: Async HTTP for messaging/web, QQ bot & Wechat messaging needs this'
            'python-mcp: Model Context Protocol support'
            'python-anthropic: Anthropic Claude API support'
            'python-faster-whisper: Local voice transcription'
            'python-sounddevice: Audio I/O for voice'
            'python-numpy: Numerical computing for voice/other'
            'python-simple-term-menu: Interactive CLI menu'
            'python-slack-sdk: Slack integration'
            'python-qrcode: QR code generation for auth'
            'python-exa-py: Exa web search backend'
            'python-firecrawl-py: Firecrawl web search backend'
            'python-fal-client: Fal image generation backend'
            'python-edge-tts: Edge TTS TTS backend'
            'python-brotlicffi: Brotli compression for aiohttp'
            'python-mautrix: Matrix messaging support'
            'python-aiosqlite: SQLite async for Matrix'
            'python-asyncpg: PostgreSQL async for Matrix'
            'python-aiohttp-socks: SOCKS proxy for Matrix'
            'python-defusedxml: XML hardening for WeCom')
makedepends=('git' 'python-installer' 'python-wheel' 'python-build' 'python-setuptools>=84.1.0' 'pnpm>=12')
# Bun / JS bundles and generated assets should not be stripped.
options=('!strip' '!debug')
source=(
    "v${tag}.tar.gz::${url}/archive/refs/tags/v${tag}.tar.gz"
    "0002-use-hermes-wrapper-for-systemd-gateway.patch"
    "0003-preserve-system-python-for-arch-package.patch"
    "0004-publish-plugins-with-distro-python.patch"
    "test-external-plugins.py"
    "0005-recognize-pacman-runtime-and-diagnostics.patch"
    "test-arch-diagnostics.py"
    "hermes-wrapper"
    "check-package.py"
)
sha256sums=('e3f586ad2fa3fb701b945c900c15c2d78db439b18492da530fc31dff209e4098'
            '658cf475a1b8a064616136f2c2c659f97a8162ec4294ad8c8df4cfe03a41a6cc'
            'e433a8ed6b48ae6b7de2772bb797be96db7b0a5d54d45c9e72310bcac633f4ff'
            '9793d75e47452918923805828466f9d66e5536784cce7f2a074a96c86bbcad55'
            '2bdc5b2fb43298b41587270799bebbe683a084dc0345c5d8674325732cf1c6fa'
            'b55c0bc722b501796c4b27968684fda81c0ddc037511a20a0795b5a97eeb6d7f'
            'ad0dfd55a811dd1c047590eefb817e25b756959f218785c1b7887e213cf4c970'
            '10d3ca69a6b62a22cb00bc6ec6e6334a0119e83a0e8e035f845895c884bba7f2'
            '58019858b759cd4e2f49b5cf462f1626f4a149ca4640da50251f9156ec005d11')

prepare() {
  cd "${srcdir}/${_pkgname}-${tag}"
  # Arch Linux packaging uses distro setuptools.
  # Relax upstream's setuptools pin so the package can build with
  # the current Arch Python toolchain.
  sed -i \
    -e 's/setuptools>=77.0,<83/setuptools>=77.0/' \
    -e 's/setuptools==84.1.0/setuptools>=84.1.0/' \
    -e "s/version = \"0.0.0\"/version = \"${pkgver}\"/" \
    pyproject.toml
  # Use the packaged hermes wrapper for generated systemd units.
  # This preserves HERMES_* runtime asset environment variables.
  patch -p1 < "${srcdir}/0002-use-hermes-wrapper-for-systemd-gateway.patch"
  patch -p1 < "${srcdir}/0003-preserve-system-python-for-arch-package.patch"
  patch -p1 < "${srcdir}/0004-publish-plugins-with-distro-python.patch"
  patch -p1 < "${srcdir}/0005-recognize-pacman-runtime-and-diagnostics.patch"
  # Arch supplies pnpm; retain workspace engines and the frozen dependency lock.
  python -c 'import json; from pathlib import Path; p=Path("package.json"); d=json.loads(p.read_text()); del d["scripts"]["preinstall"]; p.write_text(json.dumps(d, indent=2) + "\n")'
}

build() {
  cd "${srcdir}/${_pkgname}-${tag}"
  export CI=1 TMPDIR="${srcdir}/.build-tmp"
  install -d "${TMPDIR}"

  # Upstream blocks normal wheel builds because runtime assets are not included.
  # We package those assets separately below, matching the upstream Nix layout.
  GIT_CEILING_DIRECTORIES="${srcdir}" python scripts/write_install_stamp.py --output install-stamp.json \
    --commit "${_commit}" --branch "v${tag}" --dirty --base-version "${pkgver}" --distance 0 \
    --source build --distribution pacman --update-mechanism external
  HERMES_NIX_BUILD=1 python -m build --wheel --no-isolation --quiet

  # Only compile the dashboard and TUI, not the Electron desktop workspace.
  pnpm --filter . --filter web... --filter hermes-tui... install --frozen-lockfile
  pnpm --dir web run build
  pnpm --dir ui-tui run build
}

check() {
  cd "${srcdir}/${_pkgname}-${tag}"
  HERMES_INSTALL_ROOT="$PWD" PYTHONPATH=. python "${srcdir}/check-package.py"
  HERMES_INSTALL_ROOT="$PWD" PYTHONPATH=. python "${srcdir}/test-external-plugins.py"
  HERMES_INSTALL_ROOT="$PWD" PYTHONPATH=. python "${srcdir}/test-arch-diagnostics.py"
}

package() {
  cd "${srcdir}/${_pkgname}-${tag}"

  python -m installer --destdir="${pkgdir}" --prefix=/usr dist/*.whl

  install -Dm644 LICENSE "${pkgdir}/usr/share/licenses/${pkgname}/LICENSE"

  local _share="${pkgdir}/usr/share/hermes-agent"

  install -d "${_share}"
  install -m644 install-stamp.json "${_share}/install-stamp.json"

  # Runtime assets intentionally omitted from the Python wheel.
  # Keep them under /usr/share and expose them through HERMES_* in the wrapper.
  cp -r plugins "${_share}/plugins"
  cp -r plugin-catalog "${_share}/plugin-catalog"
  cp -r locales "${_share}/locales"

  # Bundled skills and optional-skills are intentionally not packaged.
  # Users can manage skills separately through Hermes' skill management.

  find "${_share}" -type d -name '__pycache__' -prune -exec rm -rf '{}' +
  find "${_share}" -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

  test -f hermes_cli/web_dist/index.html
  cp -r hermes_cli/web_dist "${_share}/web_dist"

  test -f ui-tui/dist/entry.js
  install -d "${pkgdir}/usr/lib/hermes-agent/ui-tui"
  cp -r ui-tui/dist "${pkgdir}/usr/lib/hermes-agent/ui-tui/dist"
  install -Dm644 ui-tui/package.json "${pkgdir}/usr/lib/hermes-agent/ui-tui/package.json"

  install -d "${pkgdir}/usr/lib/hermes-agent"

  # Preserve the wheel-generated console scripts and wrap them with
  # the runtime environment required by the split asset layout.
  local _cmd
  for _cmd in hermes hermes-agent hermes-acp; do
      test -x "${pkgdir}/usr/bin/${_cmd}"
      mv "${pkgdir}/usr/bin/${_cmd}" "${pkgdir}/usr/lib/hermes-agent/${_cmd}.real"
      ln -s /usr/lib/hermes-agent/hermes-wrapper "${pkgdir}/usr/bin/${_cmd}"
  done

  install -Dm755 "${srcdir}/hermes-wrapper" "${pkgdir}/usr/lib/hermes-agent/hermes-wrapper"

  # Git checkouts inherit the build umask; packaged runtime files are public
  chmod -R a+rX "${pkgdir}/usr"

  # Packaging sanity checks.
  test -z "$(find "${pkgdir}/usr" -type d ! -perm -0555 -print -quit)"
  test -z "$(find "${pkgdir}/usr" -type f ! -perm -0444 -print -quit)"
  test -f "${_share}/plugins/platforms/discord/plugin.yaml"
  test -f "${_share}/plugin-catalog/wecom.yaml"
  test -d "${_share}/locales"
  test -f "${_share}/web_dist/index.html"
  test -f "${pkgdir}/usr/lib/hermes-agent/ui-tui/dist/entry.js"
  node --check "${pkgdir}/usr/lib/hermes-agent/ui-tui/dist/entry.js"
}
