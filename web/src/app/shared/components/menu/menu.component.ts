import { ChangeDetectionStrategy, ChangeDetectorRef, Component, Input, OnInit, ViewEncapsulation } from "@angular/core";
import { SharedModule } from "@app/shared/shared.module";
import { LayoutService } from "@app/services/layout/layout.service";
import { AppState } from "@app/app.state";

import { MenuModule } from 'primeng/menu';
import { BadgeModule } from 'primeng/badge';
import { MenuItem } from "primeng/api";
import { MenuService } from "./menu.service";
import { Router } from "@angular/router";
import { BaseAppComponent } from "../base-app.component";
// import { PanelMenuModule } from 'primeng/panelmenu';

@Component({
	selector: 'app-menu',
	standalone: true,
	imports: [
		SharedModule,
		MenuModule,
		// PanelMenuModule,
		BadgeModule,
	],
	styleUrls: [
		'../sidebar/sidebar.component.scss',
		'menu.component.scss',
	],
	templateUrl: 'menu.component.html',
	encapsulation: ViewEncapsulation.None,
	changeDetection: ChangeDetectionStrategy.OnPush,
})
export class MenuComponent extends BaseAppComponent implements OnInit {
	@Input() onlyIcons: boolean = false;
	public menuItems: MenuItem[] = [];

	constructor(
		private router: Router,
		private menuService: MenuService,
		private layout: LayoutService,
	) { super(); }

	ngOnInit() {
		this.buildMenu();
	}

	private buildMenu() {
		MenuService.menuBuilder(this.router).then((menu) => {
			this.menuItems = menu;
			this.refresh();
		});
	}
}

