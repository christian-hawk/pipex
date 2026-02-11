import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NewCompassStepButtons } from './new-compass-step-buttons';

describe('NewCompassStepButtons', () => {
  let component: NewCompassStepButtons;
  let fixture: ComponentFixture<NewCompassStepButtons>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NewCompassStepButtons]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NewCompassStepButtons);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
