import { Component, Input } from '@angular/core';
import { MenuItem } from 'primeng/api';
import { RouterModule } from '@angular/router';
import { CommonModule } from '@angular/common';
import { StyleClassModule } from 'primeng/styleclass';
import { LayoutService } from '@services/layout/layout.service';
import { FontAwesomeSharedModule } from '@app/services/layout/font-awesome.module';

@Component({
	selector: 'app-topbar',
	standalone: true,
	imports: [
		RouterModule,
		CommonModule,
		StyleClassModule,
		FontAwesomeSharedModule,
	],
	styleUrl: 'topbar.component.scss',
	templateUrl: `topbar.component.html`,
})
export class AppTopbar {
	@Input() title: string = "";
	items!: MenuItem[];
	public darkIcon: string;

	constructor(public layoutService: LayoutService) {
		this.darkIcon = layoutService.isDarkTheme ? 'sun' : 'moon';
	}

	toggleDarkMode() {
		this.layoutService.toggleDarkMode();
	}
}
