import { existsSync } from 'node:fs';
import { mkdir, mkdtemp } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import puppeteer from 'puppeteer-core';

export async function openChrome({ player = false, label = 'frames', args = [] } = {}) {
  const choices = [process.env.CHROME_PATH,
    process.env.ProgramFiles && join(process.env.ProgramFiles, 'Google/Chrome/Application/chrome.exe'),
    process.env.LOCALAPPDATA && join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe'),
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].filter(Boolean);
  const executablePath = choices.find(existsSync);
  if (!executablePath) throw new Error('Set CHROME_PATH to the Chrome executable.');
  const root = resolve('codex_tmp/chrome');
  await mkdir(root, { recursive: true });
  const profile = await mkdtemp(join(root, label + '-'));
  return puppeteer.launch({
    executablePath, headless: true, userDataDir: profile,
    defaultViewport: { width: player ? 1280 : 1920, height: player ? 800 : 1080, deviceScaleFactor: 1 },
    args: ['--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-extensions','--disable-background-networking','--no-first-run', ...args]
  });
}
