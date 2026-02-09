import { Component, Input, OnInit, ViewEncapsulation, Output, EventEmitter } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { CompassService } from '../../compass.service';
import { SharedModule } from '@app/shared/shared.module';
import { ChipModule } from 'primeng/chip';
import { CompassApi } from '../../compass.api';
import { iCompassAdvisor } from '../../compass.interface';

@Component({
	selector: 'app-advisors-chips',
	imports: [
		SharedModule,
		ChipModule,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './advisors-chips.html',
	styleUrl: './advisors-chips.scss',
	encapsulation: ViewEncapsulation.None,
})
export class AdvisorsChips extends BaseAppComponent implements OnInit {
	@Input() type: "preparation" | "reviewers" = "reviewers";
	@Input() selected: iCompassAdvisor[] = [];
	@Output() selectedChange = new EventEmitter<iCompassAdvisor[]>();
	public advisors: iCompassAdvisor[] = [];

	constructor (
		private compassService: CompassService,
	) { super(); }

	ngOnInit(): void {
		this.loadAdvisors();
	}

	public async loadAdvisors() {
		this.setLoading(true);
		this.advisors = await this.compassService.getAdvisors();
		this.checkSelected();
		this.setLoading(false);
	}

	public toggleAdvisor(advisor: iCompassAdvisor) {
		const idx = this.selected.findIndex(a => a.userId === advisor.userId);
		let newSelected: iCompassAdvisor[];
		if (idx > -1) {
			newSelected = this.selected.filter(a => a.userId !== advisor.userId);
		} else {
			newSelected = [...this.selected, advisor];
		}
		this.selected = newSelected;
		this.selectedChange.emit(newSelected);
		this.checkSelected();
	}

	private checkSelected() {
		this.advisors.forEach(adv => adv.selected = false);
		this.selected.forEach(advisor => {
			const idx = this.advisors.findIndex(a => a.userId === advisor.userId);
			if (idx > -1) this.advisors[idx].selected = true;
		});
		this.refresh();
	}


}
