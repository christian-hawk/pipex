import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AdvisorsChips } from './advisors-chips';

describe('AdvisorsChips', () => {
  let component: AdvisorsChips;
  let fixture: ComponentFixture<AdvisorsChips>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AdvisorsChips]
    })
    .compileComponents();

    fixture = TestBed.createComponent(AdvisorsChips);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
