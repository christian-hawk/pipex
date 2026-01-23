import { ChangeDetectionStrategy, ChangeDetectorRef, Component, ElementRef, OnInit } from '@angular/core';
import { MenuComponent } from '../menu/menu.component';
import { LayoutService, MenuMode } from '@app/services/layout/layout.service';
import { CommonModule } from '@angular/common';
import { SharedModule } from '@app/shared/shared.module';
import { BaseAppComponent } from '../base-app.component';
import { Router } from '@angular/router';

@Component({
	selector: 'app-sidebar',
	standalone: true,
	changeDetection: ChangeDetectionStrategy.OnPush,
	imports: [
		SharedModule,
    CommonModule,
    MenuComponent,
	],
	styleUrl: 'sidebar.component.scss',
	templateUrl: 'sidebar.component.html',
})
export class SidebarComponent extends BaseAppComponent implements OnInit {
	public onlyIcons: boolean = false;

	constructor(
		public layoutService: LayoutService,
		public route: Router,
	) { super(); }

	ngOnInit(): void {
		this.layoutService.menuModeChange.subscribe((mode: MenuMode) => {
			this.onlyIcons = (mode == "icons");
			this.refresh();
		});
	}

	public compassClick() {
		this.route.navigate(["app", "compass", "new"]);
	}

	public toggleIcons() {
		this.onlyIcons = !this.onlyIcons;
		this.layoutService.menuToggle();
	}
}
