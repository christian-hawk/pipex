import { EventEmitter, Injectable, Inject, PLATFORM_ID, } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';

export type MenuMode = "icons" | "static" | "hide" | "overlay";

@Injectable({
	providedIn: 'root'
})
export class LayoutService {
	public menuMode: MenuMode;
	public menuModeChange: EventEmitter<MenuMode> = new EventEmitter<MenuMode>();
	public isDarkTheme: boolean = false;

	constructor(@Inject(PLATFORM_ID) private platformId: Object) {
		this.menuMode = this.isDesktop() ? 'static' : 'hide';
	}

	isMobile = () => {
		if (isPlatformBrowser(this.platformId)) {
			return window.innerWidth < 640;
		}
		return false;
	};

	isDesktop = () => {
		if (isPlatformBrowser(this.platformId)) {
			return window.innerWidth > 1024;
		}
		return false;
	};

	isTablet = () => {
		if (isPlatformBrowser(this.platformId)) {
			const width = window.innerWidth;
			return width <= 1024 && width > 640;
		}
		return false;
	};

	public menuToggle() {
		if(this.isDesktop()) {
			this.menuMode = this.menuMode == "static" ? "icons" : "static";
		} else {
			this.menuMode = this.menuMode == "overlay" ? "hide" : "overlay";
		}
		this.menuModeChange.emit(this.menuMode);
		console.log("toggling menu", this.menuMode);
	}

	public toggleDarkMode() {
		this.isDarkTheme = !this.isDarkTheme;
		if (this.isDarkTheme) {
			document.documentElement.classList.add('app-dark');
		} else {
			document.documentElement.classList.remove('app-dark');
		}
	}

}
